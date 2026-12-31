#requires -Version 5.1
# Activate the Weasel TSF profile for the calling thread/process.
# Dot-source this file, then call Activate-WeaselProfile inside the UI thread
# before sending keystrokes.

if (-not ('WeaselIme.Activator' -as [type])) {
  Add-Type -Language CSharp -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

namespace WeaselIme {
  public static class Activator {
    [ComImport, Guid("71c6e74c-0f28-11d8-a82a-00065b84435c"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    private interface ITfInputProcessorProfileMgr {
      [PreserveSig] int ActivateProfile(uint dwProfileType, ushort langid,
        ref Guid clsid, ref Guid guidProfile, IntPtr hkl, uint dwFlags);
    }

    [DllImport("ole32.dll")]
    private static extern int CoCreateInstance(ref Guid rclsid, IntPtr pUnkOuter,
      uint dwClsContext, ref Guid riid, [MarshalAs(UnmanagedType.IUnknown)] out object ppv);

    public static int Activate(Guid clsidTextService, Guid guidProfile, ushort langid, uint flags) {
      Guid clsidMgr = new Guid("33C53A50-F456-4884-B049-85FD643ECFED");
      Guid iidMgr = new Guid("71c6e74c-0f28-11d8-a82a-00065b84435c");
      object o;
      int hr = CoCreateInstance(ref clsidMgr, IntPtr.Zero, 1, ref iidMgr, out o);
      if (hr != 0 || o == null) return hr;
      try {
        var mgr = (ITfInputProcessorProfileMgr)o;
        return mgr.ActivateProfile(1, langid, ref clsidTextService, ref guidProfile, IntPtr.Zero, flags);
      } finally {
        Marshal.ReleaseComObject(o);
      }
    }
  }
}
"@
}

function Activate-WeaselProfile {
  # default: thread-scoped activation (0); TF_IPPMF_FORPROCESS = 0x10000000
  param([uint32]$Flags = 0)
  $clsid = [Guid]'A3F4CDED-B1E9-41EE-9CA6-7B4D0DE6CB0A'
  $profile = [Guid]'3D02CAB6-2B8E-4781-BA20-1C9267529467'
  [WeaselIme.Activator]::Activate($clsid, $profile, 0x0804, $Flags)
}
