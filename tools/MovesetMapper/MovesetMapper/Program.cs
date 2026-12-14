using System;
using System.IO;
using System.Windows.Forms;
using MovesetMapper.Core;
using MovesetMapper.Gui;

namespace MovesetMapper
{
    public static class Program
    {
        /// <summary>True under the headless tests: dialogs print instead of showing.</summary>
        public static bool Headless { get; set; }

        public static string ErrorLog { get { return Path.Combine(Application.StartupPath, "MovesetMapper_errors.log"); } }

        [STAThread]
        static void Main(string[] args)
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.SetUnhandledExceptionMode(UnhandledExceptionMode.CatchException);
            Application.ThreadException += (s, e) => Report(e.Exception);
            AppDomain.CurrentDomain.UnhandledException += (s, e) => Report(e.ExceptionObject as Exception);
            Project.ModAnimNamesPath = Path.Combine(Application.StartupPath, "ModAnimNames.txt");
            var form = new MainForm();
            if (args.Length > 0 && File.Exists(args[0])) form.Shown += (s, e) => form.OpenMapping(args[0]);
            Application.Run(form);
        }

        static void Report(Exception e)
        {
            if (e == null) return;
            try { File.AppendAllText(ErrorLog, DateTime.Now.ToString("s") + "  " + e + Environment.NewLine + Environment.NewLine); }
            catch (Exception) { }
            MessageBox.Show("Something went wrong:\n" + e.Message + "\n\nThe details are in " + ErrorLog, "Moveset Mapper",
                            MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }
}
