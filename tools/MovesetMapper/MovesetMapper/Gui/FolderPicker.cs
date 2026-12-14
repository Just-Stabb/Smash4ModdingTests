using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;

namespace MovesetMapper.Gui
{
    /// <summary>Picks a folder with the Explorer-style dialog (the Vista+ common item dialog: IFileOpenDialog with
    /// FOS_PICKFOLDERS, through COM; it has the address bar a path can be pasted in) instead of WinForms' folder tree.
    /// Falls back to FolderBrowserDialog when that dialog can't be used: not Windows (Mono on Linux / macOS), Mono on
    /// Windows, or the COM object can't be created or shown. Returns the folder, or null when cancelled.</summary>
    public static class FolderPicker
    {
        public const string Explorer = "explorer", Tree = "tree";

        /// <summary>How the last Pick showed its dialog: "explorer" or "tree" (the fallback).</summary>
        public static string LastMethod { get; private set; }
        /// <summary>Why the last Pick fell back (empty when it didn't).</summary>
        public static string LastFallbackReason { get; private set; }

        /// <summary>Tests: shows the fallback dialog instead of FolderBrowserDialog.ShowDialog (Xvfb can't click it).</summary>
        public static Func<FolderBrowserDialog, IWin32Window, DialogResult> ShowFallback = (d, owner) => d.ShowDialog(owner);
        /// <summary>Tests: makes the Explorer dialog's creation (so the COM path) fail on purpose.</summary>
        public static Func<object> CreateDialog = () => new FileOpenDialogCom();
        /// <summary>Tests: "explorer" or "tree" instead of the system's choice (null: Method()).</summary>
        public static string ForcedMethod;

        public static bool IsMono { get { return Type.GetType("Mono.Runtime") != null; } }

        /// <summary>The dialog a system can use: the Explorer one on Windows Vista or later under .NET, else the tree.</summary>
        public static string Method(PlatformID platform, Version os, bool mono)
        {
            if (mono) return Tree;
            if (platform != PlatformID.Win32NT) return Tree;
            return os != null && os.Major >= 6 ? Explorer : Tree;
        }

        public static string Method() { return Method(Environment.OSVersion.Platform, Environment.OSVersion.Version, IsMono); }

        /// <summary>The folder the dialog opens in: the path given if it exists, else its nearest existing parent, else null.</summary>
        public static string StartFolder(string current)
        {
            try
            {
                if (string.IsNullOrEmpty(current)) return null;
                string p = Path.GetFullPath(current.Trim());
                while (!string.IsNullOrEmpty(p) && !Directory.Exists(p)) p = Path.GetDirectoryName(p);
                return string.IsNullOrEmpty(p) ? null : p;
            }
            catch (Exception) { return null; }
        }

        public static string Pick(IWin32Window owner, string title, string current)
        {
            string start = StartFolder(current);
            LastFallbackReason = "";
            if ((ForcedMethod ?? Method()) == Explorer)
            {
                try
                {
                    LastMethod = Explorer;
                    return ShowExplorer(owner, title, start);
                }
                catch (Exception e) { LastFallbackReason = e.GetType().Name + ": " + e.Message; }
            }
            else LastFallbackReason = ForcedMethod != null ? "forced" : IsMono ? "Mono" : "not Windows Vista or later";
            LastMethod = Tree;
            using (var d = new FolderBrowserDialog { Description = title, ShowNewFolderButton = true })
            {
                if (start != null) d.SelectedPath = start;
                return ShowFallback(d, owner) == DialogResult.OK && !string.IsNullOrEmpty(d.SelectedPath) ? d.SelectedPath : null;
            }
        }

        /// <summary>The Explorer dialog: throws when it can't be created or shown (Pick falls back), null on cancel.</summary>
        static string ShowExplorer(IWin32Window owner, string title, string start)
        {
            var obj = CreateDialog();
            var dlg = (IFileOpenDialog)obj;
            try
            {
                uint opts;
                Check(dlg.GetOptions(out opts));
                Check(dlg.SetOptions(opts | FOS_PICKFOLDERS | FOS_FORCEFILESYSTEM | FOS_PATHMUSTEXIST | FOS_NOCHANGEDIR));
                if (!string.IsNullOrEmpty(title)) Check(dlg.SetTitle(title));
                if (start != null)
                {
                    IShellItem item;
                    var iid = typeof(IShellItem).GUID;
                    if (SHCreateItemFromParsingName(start, IntPtr.Zero, ref iid, out item) == 0 && item != null)
                    {
                        dlg.SetFolder(item);
                        Marshal.ReleaseComObject(item);
                    }
                }
                int hr = dlg.Show(owner == null ? IntPtr.Zero : owner.Handle);
                if (hr == ERROR_CANCELLED) return null;
                Check(hr);
                IShellItem res;
                Check(dlg.GetResult(out res));
                try
                {
                    IntPtr p;
                    Check(res.GetDisplayName(SIGDN_FILESYSPATH, out p));
                    try { return Marshal.PtrToStringUni(p); }
                    finally { Marshal.FreeCoTaskMem(p); }
                }
                finally { Marshal.ReleaseComObject(res); }
            }
            finally { if (Marshal.IsComObject(obj)) Marshal.ReleaseComObject(obj); }
        }

        static void Check(int hr) { if (hr != 0) Marshal.ThrowExceptionForHR(hr); }

        const uint FOS_NOCHANGEDIR = 0x8, FOS_PICKFOLDERS = 0x20, FOS_FORCEFILESYSTEM = 0x40, FOS_PATHMUSTEXIST = 0x800;
        const uint SIGDN_FILESYSPATH = 0x80058000;
        const int ERROR_CANCELLED = unchecked((int)0x800704C7);

        [DllImport("shell32.dll", CharSet = CharSet.Unicode, PreserveSig = true)]
        static extern int SHCreateItemFromParsingName([MarshalAs(UnmanagedType.LPWStr)] string path, IntPtr pbc, ref Guid riid,
                                                      [MarshalAs(UnmanagedType.Interface)] out IShellItem item);

        [ComImport, Guid("DC1C5A9C-E88A-4dde-A5A1-60F82A20AEF7")]
        class FileOpenDialogCom { }

        [ComImport, Guid("43826D1E-E718-42EE-BC55-A1E261C37BFE"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
        interface IShellItem
        {
            [PreserveSig] int BindToHandler(IntPtr pbc, ref Guid bhid, ref Guid riid, out IntPtr ppv);
            [PreserveSig] int GetParent(out IShellItem ppsi);
            [PreserveSig] int GetDisplayName(uint sigdnName, out IntPtr ppszName);
            [PreserveSig] int GetAttributes(uint sfgaoMask, out uint psfgaoAttribs);
            [PreserveSig] int Compare(IShellItem psi, uint hint, out int piOrder);
        }

        /// <summary>IFileOpenDialog (IModalWindow : IFileDialog : IFileOpenDialog), every method in vtable order.</summary>
        [ComImport, Guid("D57C7288-D4AD-4768-BE02-9D969532D960"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
        interface IFileOpenDialog
        {
            [PreserveSig] int Show(IntPtr parent);                                    // IModalWindow
            [PreserveSig] int SetFileTypes(uint cFileTypes, IntPtr rgFilterSpec);      // IFileDialog
            [PreserveSig] int SetFileTypeIndex(uint iFileType);
            [PreserveSig] int GetFileTypeIndex(out uint piFileType);
            [PreserveSig] int Advise(IntPtr pfde, out uint pdwCookie);
            [PreserveSig] int Unadvise(uint dwCookie);
            [PreserveSig] int SetOptions(uint fos);
            [PreserveSig] int GetOptions(out uint pfos);
            [PreserveSig] int SetDefaultFolder(IShellItem psi);
            [PreserveSig] int SetFolder(IShellItem psi);
            [PreserveSig] int GetFolder(out IShellItem ppsi);
            [PreserveSig] int GetCurrentSelection(out IShellItem ppsi);
            [PreserveSig] int SetFileName([MarshalAs(UnmanagedType.LPWStr)] string pszName);
            [PreserveSig] int GetFileName(out IntPtr pszName);
            [PreserveSig] int SetTitle([MarshalAs(UnmanagedType.LPWStr)] string pszTitle);
            [PreserveSig] int SetOkButtonLabel([MarshalAs(UnmanagedType.LPWStr)] string pszText);
            [PreserveSig] int SetFileNameLabel([MarshalAs(UnmanagedType.LPWStr)] string pszLabel);
            [PreserveSig] int GetResult(out IShellItem ppsi);
            [PreserveSig] int AddPlace(IShellItem psi, int fdap);
            [PreserveSig] int SetDefaultExtension([MarshalAs(UnmanagedType.LPWStr)] string pszDefaultExtension);
            [PreserveSig] int Close(int hr);
            [PreserveSig] int SetClientGuid(ref Guid guid);
            [PreserveSig] int ClearClientData();
            [PreserveSig] int SetFilter(IntPtr pFilter);
            [PreserveSig] int GetResults(out IntPtr ppenum);                          // IFileOpenDialog
            [PreserveSig] int GetSelectedItems(out IntPtr ppsai);
        }
    }
}
