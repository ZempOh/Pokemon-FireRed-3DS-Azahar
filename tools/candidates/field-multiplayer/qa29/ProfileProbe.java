import java.lang.reflect.*;
import java.util.*;
import com.pokedaisy.app.adventure.*;
import com.pokedaisy.app.companion.data.save.*;
import java.nio.*;

class ProfileProbe {
    static final String PKG="com.pokedaisy.app.adventure.TagGen";
    static Object call(Object target,String method,Object... args) throws Exception {
        for (Method m: target.getClass().getDeclaredMethods()) if (m.getName().equals(method) && m.getParameterCount()==args.length) {
            m.setAccessible(true);
            return m.invoke(target,args);
        }
        throw new NoSuchMethodException(method);
    }
    static Object field(Object target,String name) throws Exception {
        Field f=target.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f.get(target);
    }
    static Object make(String type,Object... args) throws Exception {
        for(Constructor<?> c:Class.forName(type).getDeclaredConstructors()) if(c.getParameterCount()==args.length) {
            c.setAccessible(true);
            return c.newInstance(args);
        }
        throw new IllegalStateException(type);
    }
    static void check(boolean b,String why) { if(!b) throw new AssertionError(why); }
    static void probe(int generation,TagRules r,TagMemory m,List<byte[]> guest,boolean expected) throws Exception {
        check(r.sound(guest),"invalid guest team");
        List<byte[]> old=guest.stream().map(byte[]::clone).collect(java.util.stream.Collectors.toList());
        TagMemory readonly=new TagMemory() {
            public byte[] read(long at,int size) { return m.read(at,size); }
            public void write(long at,byte[] bytes) { throw new AssertionError("admission wrote to host"); }
            public byte[] rom(long at,int size) { return m.rom(at,size); }
        };
        boolean accepted=r.balanced(readonly,guest);
        check(accepted==expected,"Gen "+generation+" expected="+expected+" got="+accepted);
        for(int i=0;i<guest.size();i++) check(Arrays.equals(old.get(i),guest.get(i)),"changed guest");
        System.out.println("GEN"+generation+" PASS guest "+guest.size()+" accepted "+accepted+" no writes");
    }
    static void p16(byte[] b, int off, int v){b[off]=(byte)(v>>>8); b[off+1]=(byte)v;}
    // Same small Crystal record as TagGen2Test. Read the package-specific name from the Kotlin library.
    static byte[] crystal(int id, int level, int trainer, boolean fainted) throws Exception {
        byte[] b=new byte[70];
        b[0]=(byte)id; b[2]=33; b[23]=35; p16(b,6,trainer); p16(b,21,0xAAAA);
        int exp=level*level*level; b[8]=(byte)(exp>>>16); p16(b,9,exp); b[31]=(byte)level;
        int[] stats=null;
        for(Method m:CoopChallengeGen2.class.getDeclaredMethods()) if(m.getName().startsWith("stats$"))
            stats=(int[])m.invoke(CoopChallengeGen2.INSTANCE,new int[]{50,50,50,50,50,50},0xAAAA,level);
        for(int k=0;k<6;k++)p16(b,36+k*2,stats[k]);
        p16(b,34,fainted?0:stats[0]);
        b[48]=b[59]=(byte)0x80;b[49]=b[60]=0x50;
        return b;
    }

    static void selectFixture(Object test,String key,Object cart) throws Exception {
        Field f=test.getClass().getDeclaredField(key);f.setAccessible(true);f.set(test,cart);
    }
    // The DS sample uses made-up base stats. Recalculate from each tested game's tables.
    static List<byte[]> scaled(List<byte[]> template, Gen4GameData data) {
        var result=new ArrayList<byte[]>();
        for(byte[] b:template) {
            var c=Gen4BoxMon.Companion;
            long pid=Integer.toUnsignedLong(ByteBuffer.wrap(b).order(ByteOrder.LITTLE_ENDIAN).getInt());
            byte[] live=c.cryptParty(b,136,pid);
            byte[] box=c.decode(b,0).getFirst();
            var stats=ByteBuffer.wrap(live).order(ByteOrder.LITTLE_ENDIAN);
            var core=ByteBuffer.wrap(box).order(ByteOrder.LITTLE_ENDIAN);
            int dex=core.getShort(0),level=live[4],nature=(int)(pid%25);
            core.putInt(8,(int)data.expForLevel(dex,level));
            int[] base=data.baseStats(dex);
            for(int k=0;k<6;k++) {
                int v=(base[k]*2+10)*level/100;
                v=k==0?v+10+level:(v+5)*(100+(nature/5==k-1?10:0)-(nature%5==k-1?10:0))/100;
                if(k==0 && stats.getShort(6)!=0)stats.putShort(6,(short)v);
                stats.putShort(8+2*k,(short)v);
            }
            byte[] out=Arrays.copyOf(c.build(pid,box),236);
            System.arraycopy(c.cryptParty(live,0,pid),0,out,136,100);
            result.add(out);
        }
        return result;
    }
    @SuppressWarnings("unchecked")
    static void run(String n,String sha,String file,String crc,String expected,boolean challenge)throws Exception {
        TagRules r=TagGames.INSTANCE.rules(sha,new java.io.File(file),challenge);
        if (expected.equals("none")) {
            check(r==null,n+" unexpectedly enabled");
            System.out.println(n+" "+crc+" no partner battle");
            return;
        }
        check(r!=null,n);
        Object model=r instanceof TagChallenge ? field(r,"rules") : r;
        check(model.getClass().getSimpleName().equals(expected),n+" wrong rule");
        int i=model instanceof TagGen1?1:model instanceof TagGen2?2:model instanceof TagGen3?3:4;
        String type=PKG+i+"Test";
        Object t=make(type);
        System.out.println(n+" "+crc+" "+model.getClass().getSimpleName()+" wrapper="+r.getClass().getSimpleName()+" challenge="+challenge);
        if (i==1) {
            selectFixture(t,"c",field(model,"c"));
            TagMemory host=(TagMemory)call(t,"host");
            var team=r.team((TagMemory)call(t,"guest"));
            probe(i,r,host,team,true);
            List<byte[]> slots=(List<byte[]>)call(host,"party");
            for(int k=0;k<slots.size();k++) slots.get(k)[33]=(byte)(k==0||k>3?99:9);
            call(host,"party",slots);
            probe(i,r,host,team,false);
        } else if (i==2) {
            selectFixture(t,"g",field(model,"g"));
            TagMemory host=(TagMemory)make(type+"$Memory",t);
            var slots=Arrays.asList(crystal(1,55,0x1234,true),crystal(2,20,0x1234,false),crystal(3,21,0x1234,false),crystal(4,22,0x1234,false),crystal(5,23,0x1234,false));
            call(host,"party",slots);
            var team=Arrays.asList(crystal(10,20,0x7777,false),crystal(60,21,0x7777,false),crystal(69,22,0x4242,false));
            probe(i,r,host,team,true);
            slots.set(3,crystal(4,21,0x1234,false));
            call(host,"party",slots);
            probe(i,r,host,team,false);
        } else if (i==3) {
            selectFixture(t,"fireRed",field(model,"game"));
            TagMemory host=(TagMemory)call(t,"host");
            var team=Arrays.asList((byte[])field(t,"pidgey"),(byte[])field(t,"squirtle"));
            probe(i,r,host,team,true);
            host.write((long)call(field(t,"fireRed"),"getParty"),(byte[])field(t,"pidgey"));
            probe(i,r,host,team,false);
        } else {
            TagMemory host=(TagMemory)make(type+"$Memory",field(model,"config"));
            Gen4GameData data=(Gen4GameData)field(model,"game");
            List<byte[]> team=scaled((List<byte[]>)field(t,"TEAM"),data);
            var foes=Collections.singletonMap(1,field(t,"FOES"));
            call(host,"ask",scaled((List<byte[]>)field(t,"OWN"),data),1L,foes,2);
            probe(i,r,host,team,true);
            call(host,"ask",team.subList(0,2),1L,foes,2);
            probe(i,r,host,team,false);
        }
    }
    public static void main(String[] args) throws Exception {
        int failed=0;
        System.setProperty("java.io.tmpdir",new java.io.File(".").getCanonicalPath());
        java.util.ArrayList<String> tracks=new java.util.ArrayList<>();
        for(int i=0;i<args.length;i+=6) {
            tracks.add(args[i]);tracks.add(args[i+1]);tracks.add(args[i+5]);
        }
        com.pokedaisy.app.TrackReplay.main(tracks.toArray(new String[0]));
        for(int i=0;i<args.length;i+=6)for(boolean c:new boolean[]{false,true})try{run(args[i],args[i+1],args[i+2],args[i+3],args[i+4],c);}catch(Throwable ex){failed++;ex.printStackTrace();}
        if(failed!=0)throw new AssertionError(failed+" failures");
    }
}