using System;
using System.IO;
using System.IO.Compression;
using System.Diagnostics;
using System.Security.Cryptography;
using System.Windows.Forms;
using System.Reflection;
[assembly:AssemblyTitle("FloodSense")]
[assembly:AssemblyVersion("0.1.4.0")]
class GeoRescueLauncher {
 const string root=@"D:\Chatgpt projects\GeoRescue-AI";
 static string home=AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
 static string Check(string path) {
  var full=Path.GetFullPath(path);
  if(!full.StartsWith(root+"\\",StringComparison.OrdinalIgnoreCase)||full!=path||full.Substring(3).Contains(":"))throw new IOException("Use the FloodSense project on D:");
  for(string p=full;p!=null;p=Path.GetDirectoryName(p)){
   if((File.Exists(p)||Directory.Exists(p))&&(File.GetAttributes(p)&FileAttributes.ReparsePoint)!=0)throw new IOException("Linked path");
  }
  return full;
 }
 [STAThread] static int Main(string[] args){
  try{
   Check(home);
   Directory.SetCurrentDirectory(root);
   foreach(var n in "TEMP TMP TMPDIR APPDATA LOCALAPPDATA USERPROFILE HOME PYTHONPYCACHEPREFIX XDG_CACHE_HOME PROJ_USER_WRITABLE_DIRECTORY GDAL_PAM_PROXY_DIR QTWEBENGINE_PROFILE QTWEBENGINE_CACHE_PATH MPLCONFIGDIR TORCH_HOME HF_HOME PIP_CACHE_DIR CONDA_PKGS_DIRS CONDA_ENVS_PATH npm_config_cache".Split(' ')){
    string p=Check(root+@"\.local\"+(n.StartsWith("TMP")||n=="TEMP"?"temp":"cache\\"+n));
    Directory.CreateDirectory(p);
    Environment.SetEnvironmentVariable(n,p);
   }
   foreach(var name in new[]{"runtime","reports","runs"})Directory.CreateDirectory(Check(root+"\\"+name));
   Environment.SetEnvironmentVariable("PROJ_NETWORK","OFF");
   Environment.SetEnvironmentVariable("GDAL_PAM_ENABLED","NO");
   Environment.SetEnvironmentVariable("OPENBLAS_NUM_THREADS","1");
   Environment.SetEnvironmentVariable("CUDA_VISIBLE_DEVICES","-1");
#if SETUP
   string dest=Check(root+@"\installed\FloodSense-0.1.4");
   string tmp=Check(dest+".partial");
   string archive=Check(home+@"\FloodSense-0.1.4.zip");
   if(Directory.Exists(dest)||Directory.Exists(tmp))throw new IOException("Install folder already exists. Existing files preserved.");
   if(new DriveInfo("D").AvailableFreeSpace<1500000000)throw new IOException("Insufficient storage");
   using(var file=File.OpenRead(archive)){
    using(var sha=SHA256.Create())if(BitConverter.ToString(sha.ComputeHash(file)).Replace("-","")!="ZIP_HASH")throw new IOException("Portable ZIP checksum mismatch.");
    file.Position=0;
    using(var zip=new ZipArchive(file,ZipArchiveMode.Read)){
     long total=0;
     var names=new System.Collections.Generic.HashSet<string>(StringComparer.OrdinalIgnoreCase);
     foreach(var entry in zip.Entries){
      string path=Check(tmp+"\\"+entry.FullName.Replace('/','\\'));
      total+=entry.Length;
      if(!names.Add(path)||entry.Name==""||total>1300000000||((entry.ExternalAttributes>>16)&61440)==40960)throw new IOException("Invalid archive.");
     }
     foreach(var entry in zip.Entries){
      string path=Check(tmp+"\\"+entry.FullName.Replace('/','\\'));
      Directory.CreateDirectory(Path.GetDirectoryName(path));
      using(var source=entry.Open())using(var output=new FileStream(path,FileMode.CreateNew))source.CopyTo(output);
     }
    }
   }
   Directory.Move(tmp,dest);
   if(args.Length==0)MessageBox.Show("Installed FloodSense in "+dest,"FloodSense");
   return 0;
#else
   string mode=args.Length==0?"desktop":args[0];
   if(mode!="desktop"&&mode!="capture"&&mode!="pilot"&&mode!="check")throw new IOException("Invalid mode");
   var info=new ProcessStartInfo(Check(home+@"\runtime\python.exe"),"-B -m geoai "+mode);
   info.WorkingDirectory=root;
   info.UseShellExecute=false;
   info.CreateNoWindow=true;
   info.RedirectStandardOutput=info.RedirectStandardError=true;
   using(var child=Process.Start(info)){
    var output=child.StandardOutput.ReadToEndAsync();
    var error=child.StandardError.ReadToEndAsync();
    child.WaitForExit();
    File.WriteAllText(Check(root+@"\.local\temp\"+Guid.NewGuid()+".log"),output.Result+error.Result);
    if(child.ExitCode!=0&&args.Length==0)MessageBox.Show("Cannot open FloodSense. Check the run and runtime files.","FloodSense");
    return child.ExitCode;
   }
#endif
  }catch(Exception e){if(args.Length==0)MessageBox.Show(e.Message,"FloodSense");else Console.Error.WriteLine(e.Message);return 1;}
 }
}








