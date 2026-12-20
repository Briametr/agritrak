# Build AgriTrack APK from an Android phone using GitHub Actions

This workflow uses GitHub's cloud runner. You do not need a PC or Android Studio.

## Upload the project
1. Sign in to GitHub in your phone browser.
2. Create a **private** repository named `AgriTrack`.
3. Open the repository and choose **Add file → Upload files**.
4. Extract this ZIP on your phone first if your file manager supports it, then upload the contents of the `AgriTrack_Fresh` folder (including the hidden `.github` folder). If GitHub mobile upload hides dot-folders, use GitHub's web interface in desktop-site mode or upload the ZIP and extract it using GitHub Codespaces; do not upload secrets.
5. Commit the files to the `main` branch.

## Run the cloud build
1. In the repository, open **Actions**.
2. Select **Build AgriTrack Android APK**.
3. Press **Run workflow** and confirm.
4. Wait for the workflow to finish. A green check means the build completed.
5. Open the completed run, scroll to **Artifacts**, and download `AgriTrack-Android-APK`.
6. Extract the downloaded artifact ZIP and tap `app-release.apk` to install. Android may ask you to allow installation from that browser/file manager; only allow it for this APK after confirming it came from your private repository's successful workflow.

## Important limitations of this starter
- The present Flutter screen is a starter dashboard. Several module tiles are placeholders and do not yet provide complete worker, attendance, payroll, sales, farm-photo, commodity-editing, planning, AI or messaging workflows.
- API URLs still contain `YOUR-DOMAIN.example`; backend hosting and HTTPS configuration are not included.
- Do not enter real worker or payroll data until authentication, backend hosting, permissions, backups, and security have been completed and tested.
- A successful APK build only proves the Android package compiled; it does not mean the cloud backend or all business functions are production-ready.
