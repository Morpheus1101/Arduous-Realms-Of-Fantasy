# GitHub setup and local development (Windows)
This repository does not have a GitHub remote yet. The v0.15.0-beta commit was created by the project setup process; set your own Git author identity for future commits.

## Clone the supplied Git bundle
Install Git for Windows if needed: https://git-scm.com/download/win
Download `Arduous_Realms_of_Fantasy_v0.15_Git.bundle` to Downloads.
In PowerShell, check that the destination is absent or empty. Do not delete or overwrite work that already exists.

```powershell
git --version
New-Item -ItemType Directory -Force -Path "D:\Minecraft Mod Dev" | Out-Null
git clone -b main "$env:USERPROFILE\Downloads\Arduous_Realms_of_Fantasy_v0.15_Git.bundle" "D:\Minecraft Mod Dev\Arduous Realms Of Fantasy"
Set-Location "D:\Minecraft Mod Dev\Arduous Realms Of Fantasy"
git status
git log -1 --oneline
git tag
```

If that directory already contains files, clone to a new sibling directory e.g. `D:\Minecraft Mod Dev\Arduous Realms Of Fantasy - Git`, then compare and migrate changes deliberately.

## Create an empty repository on GitHub
Sign in to https://github.com/new, name the repository `arduous-realms-of-fantasy`, select Private unless you intend public distribution, and leave README, .gitignore and license unchecked. Click Create repository.

Back in PowerShell:
```powershell
git config user.name "YOUR NAME"
git config user.email "YOUR GITHUB EMAIL OR NOREPLY EMAIL"
git remote set-url origin "https://github.com/YOUR_USERNAME/arduous-realms-of-fantasy.git"
git remote -v
git push -u origin main
git push origin v0.15.0-beta
```
On first push, Git Credential Manager may open a browser sign-in/authorization prompt. Sign in to your own GitHub account. Do not put your password or token into commands or files.

The bundled clone starts with origin pointing to the local bundle file. Replacing it with the GitHub HTTPS URL is required. If there is no origin, use `git remote add origin <URL>` instead.

## Build and update
Install a Java 21 JDK, and ensure JAVA_HOME points to it.
```powershell
.\gradlew.bat build
git status
git add .
git commit -m "Describe your actual changes"
git push
```

The built mod is in `build\libs\arduousfantasy-0.15.0-beta.jar`. The version tag records the baseline; do not move the tag after publishing. Build artifacts can be uploaded separately to a GitHub Release. Do not commit logs, downloaded libraries, worlds, credentials or generated build output. To pull changes safely use `git pull --ff-only` from a clean working tree.
