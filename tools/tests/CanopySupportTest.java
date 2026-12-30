package com.arduous.fantasy;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.Map;
import java.util.Random;
import java.util.Set;

public final class CanopySupportTest {
    private static CanopySupport.Cell c(int x,int y,int z) {
        return new CanopySupport.Cell(x,y,z);
    }
    private static void check(boolean result, String message) {
        if (!result) throw new AssertionError(message);
    }
    private static Set<CanopySupport.Cell> stem(int h) {
        Set<CanopySupport.Cell> logs = new HashSet<>();
        for (int y=0;y<h;y++) logs.add(c(0,y,0));
        return logs;
    }
    private static Set<CanopySupport.Cell> crown(int y,int radius,int layers,Set<CanopySupport.Cell> logs) {
        Set<CanopySupport.Cell> leaves = new HashSet<>();
        for (int dy=0;dy<layers;dy++) for (int x=-radius;x<=radius;x++)
            for (int z=-radius;z<=radius;z++)
                if (x*x+z*z<=radius*radius && !logs.contains(c(x,y+dy,z))) leaves.add(c(x,y+dy,z));
        return leaves;
    }
    private static int verify(Set<CanopySupport.Cell> original, Set<CanopySupport.Cell> leaves,
                              Map<CanopySupport.Cell,CanopySupport.Cell> branches) {
        Set<CanopySupport.Cell> logs = new HashSet<>(original);
        for (var e : branches.entrySet()) {
            var p=e.getKey(); var parent=e.getValue();
            check(logs.contains(parent),"floating branch");
            check(Math.abs(p.x()-parent.x())+Math.abs(p.y()-parent.y())+Math.abs(p.z()-parent.z())==1,
                  "nonadjacent branch");
            logs.add(p);
        }
        var d=CanopySupport.distances(logs, leaves);
        for(var p:leaves) check(d.getOrDefault(p,7)<=6,"unsupported leaf: "+p);
        check(CanopySupport.distances(Set.of(),leaves).isEmpty(),"decay rule changed");
        return branches.size();
    }
    public static void main(String[] args) {
        Set<CanopySupport.Cell> logs=stem(12);
        var compact=crown(10,2,2,logs);
        check(CanopySupport.plan(logs,compact,p->false).branchParents().isEmpty(),"compact tree changed");
        var wide=crown(9,8,5,logs);
        var plan=CanopySupport.plan(logs,wide,p->false);
        int count=verify(logs,wide,plan.branchParents());
        check(count>0 && count<wide.size()/3,"unreasonable branch quantity");
        System.out.println("Wide crown: "+wide.size()+" foliage cells, "+count+" connected support logs");
        var bigger=stem(32);
        // Four-column trunk and broad layered crown, like a 2x2 giant tree.
        for(int y=0;y<32;y++){bigger.add(c(1,y,0));bigger.add(c(0,y,1));bigger.add(c(1,y,1));}
        var giant=crown(26,10,9,bigger);
        for(int y=20;y<26;y++) giant.add(c(9,y,0));
        var giantPlan=CanopySupport.plan(bigger,giant,p->false);
        int gc=verify(bigger,giant,giantPlan.branchParents());
        check(gc>0 && gc<giant.size()/3,"unreasonable giant branch quantity");
        System.out.println("Giant crown: "+giant.size()+" foliage cells, "+gc+" connected support logs");
        var ordered=new ArrayList<>(giant);Collections.shuffle(ordered,new Random(91));
        var again=CanopySupport.plan(bigger,new LinkedHashSet<>(ordered),p->false);
        check(new ArrayList<>(again.branchParents().entrySet()).equals(new ArrayList<>(giantPlan.branchParents().entrySet())),
              "order-dependent branch planning");

        var disconnected=Set.of(c(4,11,0),c(5,11,0),c(6,11,0));
        var bridged=CanopySupport.plan(logs,disconnected,p->true);
        verify(logs,disconnected,bridged.branchParents());
        check(bridged.branchParents().keySet().stream().anyMatch(p->!disconnected.contains(p)),"missing bridge");
        check(CanopySupport.plan(logs,disconnected,p->false).branchParents().isEmpty(),"solid obstacle overwritten");
        check(CanopySupport.plan(Set.of(),disconnected,p->true).branchParents().isEmpty(),"floating trunk fabricated");
        // Extents outside the bounded bridge budget must not cause huge scans.
        check(CanopySupport.plan(logs,Set.of(c(1_000_000,11,0)),p->{throw new AssertionError("unbounded scan");})
                .branchParents().isEmpty(),"far disconnected leaves changed");
        System.out.println("PASS: compact, wide, giant, deterministic ordering, bridged, blocked, no-trunk and bounded growth");
    }
}
