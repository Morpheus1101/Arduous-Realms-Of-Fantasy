package com.arduous.fantasy;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;
import java.util.function.Predicate;

/**
 * Plans connected supporting wood inside an already generated canopy.
 * Distances use the same six face-neighbours and six-block maximum as vanilla
 * leaves. It never treats an isolated log as support without joining it to
 * the original generated trunk.
 */
final class CanopySupport {
    static final int MAX_LEAF_DISTANCE = 6;
    private static final int BRANCH_TIP_DISTANCE = 4;
    private static final long MAX_BRIDGE_CELLS = 32768;

    record Cell(int x, int y, int z) implements Comparable<Cell> {
        Cell neighbour(int direction) {
            return switch (direction) {
                case 0 -> new Cell(x + 1, y, z);
                case 1 -> new Cell(x - 1, y, z);
                case 2 -> new Cell(x, y + 1, z);
                case 3 -> new Cell(x, y - 1, z);
                case 4 -> new Cell(x, y, z + 1);
                case 5 -> new Cell(x, y, z - 1);
                default -> throw new IllegalArgumentException("Invalid direction");
            };
        }

        @Override
        public int compareTo(Cell other) {
            int c = Integer.compare(x, other.x);
            if (c == 0) c = Integer.compare(y, other.y);
            if (c == 0) c = Integer.compare(z, other.z);
            return c;
        }
    }

    // Entries are ordered from the trunk outwards. Each value is the adjacent
    // parent log that connects the new branch cell to the existing tree.
    record Plan(Map<Cell, Cell> branchParents) {}

    private record Bounds(int minX, int minY, int minZ, int maxX, int maxY, int maxZ) {
        static Bounds of(Set<Cell> logs, Set<Cell> leaves) {
            int minX = Integer.MAX_VALUE, minY = Integer.MAX_VALUE, minZ = Integer.MAX_VALUE;
            int maxX = Integer.MIN_VALUE, maxY = Integer.MIN_VALUE, maxZ = Integer.MIN_VALUE;
            for (Set<Cell> cells : java.util.List.of(logs, leaves)) {
                for (Cell p : cells) {
                    minX = Math.min(minX, p.x()); maxX = Math.max(maxX, p.x());
                    minY = Math.min(minY, p.y()); maxY = Math.max(maxY, p.y());
                    minZ = Math.min(minZ, p.z()); maxZ = Math.max(maxZ, p.z());
                }
            }
            return new Bounds(minX, minY, minZ, maxX, maxY, maxZ);
        }

        boolean contains(Cell p) {
            return p.x() >= minX && p.x() <= maxX && p.y() >= minY && p.y() <= maxY
                    && p.z() >= minZ && p.z() <= maxZ;
        }

        boolean bounded() {
            long x = (long) maxX - minX + 1, y = (long) maxY - minY + 1, z = (long) maxZ - minZ + 1;
            return x <= MAX_BRIDGE_CELLS && y <= MAX_BRIDGE_CELLS && z <= MAX_BRIDGE_CELLS
                    && x * y * z <= MAX_BRIDGE_CELLS;
        }
    }

    static Map<Cell, Integer> distances(Set<Cell> logs, Set<Cell> leaves) {
        Map<Cell, Integer> result = new HashMap<>();
        extendDistances(logs, logs, leaves, result);
        return result;
    }

    // The incremental BFS only revisits cells if their distance improves.
    // Since distances are bounded by six, total leaf revisits are bounded.
    private static void extendDistances(Collection<Cell> sources, Set<Cell> logs,
                                        Set<Cell> leaves, Map<Cell, Integer> distance) {
        ArrayDeque<Cell> queue = new ArrayDeque<>();
        for (Cell p : sources) {
            distance.put(p, 0);
            queue.addLast(p);
        }
        while (!queue.isEmpty()) {
            Cell p = queue.removeFirst();
            int next = distance.get(p) + 1;
            if (next > MAX_LEAF_DISTANCE) continue;
            for (int i = 0; i < 6; i++) {
                Cell n = p.neighbour(i);
                if (!leaves.contains(n) || logs.contains(n)
                        || distance.getOrDefault(n, MAX_LEAF_DISTANCE + 1) <= next) continue;
                distance.put(n, next);
                queue.addLast(n);
            }
        }
    }

    static Plan plan(Set<Cell> originalLogs, Set<Cell> leaves, Predicate<Cell> canBridge) {
        if (originalLogs.isEmpty() || leaves.isEmpty()) return new Plan(Map.of());
        Map<Cell, Integer> distance = distances(originalLogs, leaves);
        if (leaves.stream().allMatch(distance::containsKey)) return new Plan(Map.of());

        Set<Cell> logs = new HashSet<>(originalLogs);
        Map<Cell, Cell> parent = new HashMap<>();
        Map<Cell, Integer> depth = new HashMap<>();
        ArrayDeque<Cell> queue = new ArrayDeque<>();
        ArrayList<Cell> sortedLogs = new ArrayList<>(logs);
        Collections.sort(sortedLogs);
        for (Cell p : sortedLogs) {
            parent.put(p, null);
            depth.put(p, 0);
            queue.addLast(p);
        }
        // Prefer real foliage paths: replace interior foliage only as needed.
        while (!queue.isEmpty()) {
            Cell p = queue.removeFirst();
            for (int i = 0; i < 6; i++) {
                Cell n = p.neighbour(i);
                if (!leaves.contains(n) || parent.containsKey(n)) continue;
                parent.put(n, p);
                depth.put(n, depth.get(p) + 1);
                queue.addLast(n);
            }
        }

        // Some foliage placers create disconnected boughs. Permit a bridge
        // only through safe, empty cells inside this tree's own bounding box.
        // Don't scan the world for normal connected canopies.
        long disconnected = leaves.stream().filter(p -> !parent.containsKey(p)).count();
        if (disconnected > 0) {
            Bounds bounds = Bounds.of(logs, leaves);
            if (bounds.bounded()) {
                ArrayList<Cell> starts = new ArrayList<>(parent.keySet());
                starts.sort(Comparator.comparingInt((Cell p) -> depth.get(p)).thenComparing(Cell::compareTo));
                queue.addAll(starts);
                Set<Cell> blocked = new HashSet<>();
                while (!queue.isEmpty() && disconnected > 0) {
                    Cell p = queue.removeFirst();
                    for (int i = 0; i < 6; i++) {
                        Cell n = p.neighbour(i);
                        if (!bounds.contains(n) || parent.containsKey(n) || blocked.contains(n)) continue;
                        if (!leaves.contains(n) && !canBridge.test(n)) {
                            blocked.add(n);
                            continue;
                        }
                        parent.put(n, p);
                        depth.put(n, depth.get(p) + 1);
                        queue.addLast(n);
                        if (leaves.contains(n)) disconnected--;
                    }
                }
            }
        }

        ArrayList<Cell> farFirst = new ArrayList<>(leaves);
        farFirst.removeIf(p -> !parent.containsKey(p));
        farFirst.sort(Comparator.comparingInt((Cell p) -> depth.get(p)).reversed().thenComparing(Cell::compareTo));
        Map<Cell, Cell> branches = new LinkedHashMap<>();
        for (Cell leaf : farFirst) {
            if (distance.getOrDefault(leaf, MAX_LEAF_DISTANCE + 1) <= MAX_LEAF_DISTANCE) continue;
            // Leave a four-block fringe of leaves at the tip where possible.
            // Stop before air gaps, so the final tip really is joined to leaves.
            Cell tip = leaf;
            for (int i = 0; i < BRANCH_TIP_DISTANCE; i++) {
                Cell prev = parent.get(tip);
                if (prev == null || !leaves.contains(prev) || logs.contains(prev)) break;
                tip = prev;
            }
            ArrayList<Cell> chain = new ArrayList<>();
            for (Cell p = tip; !logs.contains(p); p = parent.get(p)) chain.add(p);
            Collections.reverse(chain);
            for (Cell p : chain) {
                branches.put(p, parent.get(p));
                logs.add(p);
            }
            extendDistances(chain, logs, leaves, distance);
        }
        return new Plan(Collections.unmodifiableMap(branches));
    }
}
