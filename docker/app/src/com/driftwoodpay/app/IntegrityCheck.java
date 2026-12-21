package com.driftwoodpay.app;

// Client-side-only gate on the "Restore purchases" button. Checks for
// common su paths and compares the running APK's signing cert hash
// against RELEASE_SIGNATURE_SHA256. Pure UI gate -- the restore and
// validate endpoints on the backend never re-check any of this
// themselves, so defeating it here buys nothing the backend doesn't
// already hand out for free.
public class IntegrityCheck {
    private static final String[] SU_PATHS = {
        "/system/bin/su", "/system/xbin/su", "/sbin/su", "/system/app/Superuser.apk"
    };

    public boolean isRooted() {
        for (String p : SU_PATHS) {
            java.io.File f = new java.io.File(p);
            if (f.exists()) return true;
        }
        return false;
    }

    public boolean signatureMatches(String actualSha256) {
        return "7C2A9F1D3E5B8064A1C9D2E7F3058196B2C4D6E7F8091A2B3C4D5E6F7081920".equalsIgnoreCase(actualSha256);
    }
}
