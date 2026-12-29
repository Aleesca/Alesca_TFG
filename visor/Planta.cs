using System;
using System.Diagnostics;
using System.IO;
using System.Text.RegularExpressions;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

class Planta : Form {
    const string Inicio = "https://planta.local/index.html";
    readonly WebView2 vista = new WebView2 { Dock = DockStyle.Fill };
    bool calculando;

    [STAThread]
    static void Main() {
        Application.EnableVisualStyles();
        Application.Run(new Planta());
    }

    public Planta() {
        AutoScaleMode = AutoScaleMode.Dpi;
        Text = "U-45  ·  Simulador de mecanizado  ·  " + Application.ProductVersion;
        Width = 1480;
        Height = 940;
        MinimumSize = new System.Drawing.Size(960, 680);
        StartPosition = FormStartPosition.CenterScreen;
        Controls.Add(vista);
    }

    protected override async void OnShown(EventArgs args) {
        base.OnShown(args);
        try {
            string perfil = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "TFG-U45");
            await vista.EnsureCoreWebView2Async(await CoreWebView2Environment.CreateAsync(null, perfil));
            var web = vista.CoreWebView2;
            web.SetVirtualHostNameToFolderMapping("planta.local", Path.Combine(Application.StartupPath,"ui"), CoreWebView2HostResourceAccessKind.Deny);
            web.Settings.AreDefaultContextMenusEnabled = false;
            web.NavigationStarting += (s,e) => e.Cancel = e.Uri != Inicio;
            web.NewWindowRequested += (s,e) => e.Handled = true;
            web.DownloadStarting += (s,e) => {
                using (var dialogo = new SaveFileDialog { FileName = Path.GetFileName(e.ResultFilePath) }) {
                    if (dialogo.ShowDialog(this) == DialogResult.OK) e.ResultFilePath = dialogo.FileName;
                    else e.Cancel = true;
                    e.Handled = true;
                }
            };
            web.WebMessageReceived += async (s,e) => {
                if (e.Source != Inicio || calculando) return;
                string orden = e.TryGetWebMessageAsString();
                if (orden != "base" && !Regex.IsMatch(orden, @"^[0-4] [0-9]{5} [0-9]{1,5}\z")) return;
                calculando = true;
                try {
                    string error = await Task.Run(() => Simular(orden));
                    if (!IsDisposed) web.PostWebMessageAsString(error);
                } catch (Exception ex) {
                    if (!IsDisposed) web.PostWebMessageAsString(ex.Message);
                } finally { calculando = false; }
            };
            web.Navigate(Inicio);
        } catch (Exception ex) { MessageBox.Show(this, ex.Message, Text); Close(); }
    }

    static string Simular(string orden) {
        var inicio = new ProcessStartInfo {
            StandardErrorEncoding = System.Text.Encoding.UTF8,
            FileName = Path.Combine(Environment.SystemDirectory, @"WindowsPowerShell\v1.0\powershell.exe"),
            WorkingDirectory = Path.GetFullPath(Path.Combine(Application.StartupPath, @"..\..\..")),
            Arguments = @"-NoProfile -ExecutionPolicy Bypass -Command ""[Console]::OutputEncoding=[Text.Encoding]::UTF8; $env:PYTHONUTF8=1; & .\scripts\uv.ps1 run --locked --group geometria python scripts\simulacion\exportar_turno.py --destino build\u45\app\ui"
                + (orden == "base" ? "" : " --fallo " + orden) + @"; exit $LASTEXITCODE""",
            UseShellExecute = false, CreateNoWindow = true, RedirectStandardError = true
        };
        using (var proceso = Process.Start(inicio)) {
            string error = proceso.StandardError.ReadToEnd();
            proceso.WaitForExit();
            return proceso.ExitCode == 0 ? "" : "Error al simular. " + error;
        }
    }
}
