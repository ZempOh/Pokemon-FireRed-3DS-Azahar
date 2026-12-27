"""Exercise trial storage using candidate JVM classes, a Kotlin runtime and mock Android APIs.

Pass the pre-D8 class directory or JAR from the QA build and its kotlin-stdlib JAR.
All files stay inside a fresh temporary directory. No emulator or hardware is required.
"""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile


SOURCES = {
'com/pokedaisy/app/RomArchive.java':'''package com.pokedaisy.app;import java.io.*;
public class RomArchive {
 public static final RomArchive INSTANCE=new RomArchive();
 public InputStream open(File f) throws IOException {return new FileInputStream(f);}
}''',
'android/content/pm/ApplicationInfo.java':'''package android.content.pm;public class ApplicationInfo {public int flags=2;}''',
'android/content/Context.java':'''package android.content; import java.io.File; import android.content.pm.ApplicationInfo;public class Context {
 public String pkg="com.pokedaisy.app.qa898";public ApplicationInfo info=new ApplicationInfo();
 public String getPackageName(){return pkg;}public ApplicationInfo getApplicationInfo(){return info;}
 public File getExternalFilesDir(String type){return new File("fixtures/external");} public File getFilesDir(){return new File("fixtures/private");}}''',
'com/pokedaisy/app/Prefs.java':'''package com.pokedaisy.app; public class Prefs {}''',
'com/pokedaisy/app/adventure/TagNow.java':'''package com.pokedaisy.app.adventure;import java.io.File;public class TagNow {
 public static final TagNow INSTANCE=new TagNow();public File saveFor(File rom){return null;}}''',
'Check.java':'''import java.io.*;import java.nio.file.*;import com.pokedaisy.app.*;import android.content.Context;
public class Check {
 public static void main(String[] argv)throws Exception{
 Context c=new Context();File ext=new File("fixtures/external");
 var s=SavesLocation.INSTANCE;
 var p=new Prefs();File live=new SaveStates(ext,"1234abcd").getResumeFile();
 Files.writeString(live.toPath(),"untouched");
 var batt=new File(c.getFilesDir(),"saves/QA-trialashgray01.sav");
 batt.getParentFile().mkdirs();Files.writeString(batt.toPath(),"untouched");
 for(String suffix:new String[]{"gba","gb","gbc","nds"}){
 File f=new File("QA-trialashgray01."+suffix);
 Files.writeString(f.toPath(), "same ROM");
 File marker=s.freshBootFor$PokeDaisy_app_dev(c, f);
 File regular=new File("QA-normal."+suffix);
 Files.writeString(regular.toPath(), "same ROM");
 File ordinaryBoot=s.freshBootFor$PokeDaisy_app_dev(c, regular);
 assert marker.getParentFile().getName().equals(ordinaryBoot.getParentFile().getName());
 assert !ordinaryBoot.exists() && !marker.equals(ordinaryBoot);
 assert marker.getName().equals("boot_fresh");
 assert marker.createNewFile() && !ordinaryBoot.exists();
 assert marker.delete();
 File r=s.trialRoot$PokeDaisy_app_dev(c,f,ext);
 assert r.equals(new File(ext,"qa-trials/trialashgray01"));
 assert marker.getParentFile().getParentFile().equals(new File(r,"states"));
 File resume=new SaveStates(r,"1234abcd").getResumeFile();
 assert resume.equals(new File(ext,"qa-trials/trialashgray01/states/1234abcd/resume"));
 File battery=s.saveFor(c,p,f);
 assert battery.equals(new File(c.getFilesDir(),"qa-trials/trialashgray01/saves/QA-trialashgray01.sav"));
 Files.writeString(resume.toPath(),"disposable");Files.writeString(battery.toPath(),"disposable");
 assert Files.readString(live.toPath()).equals("untouched");
 assert Files.readString(batt.toPath()).equals("untouched");
 assert s.trialRoot$PokeDaisy_app_dev(c,new File("QA-plain."+suffix),ext)==null;
 c.pkg="com.pokedaisy.app";assert s.trialRoot$PokeDaisy_app_dev(c,f,ext)==null;
 c.pkg="com.pokedaisy.app.qa898";c.info.flags=0;assert s.trialRoot$PokeDaisy_app_dev(c,f,ext)==null;
 c.info.flags=2;
 }
 for(String name:new String[]{"QA-trialbad.gba","QA-trialashgray01.zip","QA-trialashgray01.GBA"}){
 try{s.trialRoot$PokeDaisy_app_dev(c,new File(name),ext);throw new AssertionError(name);}catch(IllegalArgumentException expected){}
 }
 System.out.println("PASS four extensions, trial and original restart markers, paths, live sentinels, package/debug guards and malformed names");
 }
}'''}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('classes', type=Path)
    parser.add_argument('stdlib', type=Path)
    parser.add_argument('--jdk-bin', type=Path, help='Directory containing java and javac')
    args = parser.parse_args()
    jdk = args.jdk_bin or Path()
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        cp = os.pathsep.join(str(p.resolve()) for p in (root, args.classes, args.stdlib))
        paths = []
        for name, content in SOURCES.items():
            path = root / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text(content, encoding='utf-8')
            paths.append(path)
        subprocess.run([jdk / 'javac', '-cp', cp, '-d', root, *paths], cwd=root, check=True)
        subprocess.run([jdk / 'java', '-ea', '-cp', cp, 'Check'], cwd=root, check=True)


if __name__ == '__main__':
    main()
