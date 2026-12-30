// From https://github.com/CHerSun/android-17-uninstall, MIT License, Copyright (c) 2026 Alexander Chernyshev.
// For the compiler only. The device has the real class, and this one never enters the jar.
package android.content.pm;

public interface IPackageDeleteObserver2 extends android.os.IInterface {
    void onUserActionRequired(android.content.Intent intent) throws android.os.RemoteException;

    void onPackageDeleted(String packageName, int returnCode, String msg) throws android.os.RemoteException;

    abstract class Stub extends android.os.Binder implements IPackageDeleteObserver2 {
        @Override
        public android.os.IBinder asBinder() {
            return this;
        }
    }
}
