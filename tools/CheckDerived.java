import com.pokedaisy.app.companion.data.RetailEngine;
import java.nio.file.*;
import java.util.*;
import java.util.zip.CRC32;
public class CheckDerived {
 public static void main(String[] args) throws Exception {
   byte[] rom=Files.readAllBytes(Path.of(args[0]));
   CRC32 crc=new CRC32();
   crc.update(rom);
   if(crc.getValue()!=0x5e704d77L) throw new AssertionError();
   var proof=RetailEngine.INSTANCE.check(new String(rom,0xac,4),rom[0xbc]&255,
     (off,len)->off<0 || off>=rom.length?null:Arrays.copyOfRange(rom,off,Math.min(rom.length,off+len)));
   if(proof==null || !proof.getRamProven() || proof.getWideRow()==null) throw new AssertionError();
   System.out.println(Integer.toUnsignedString(proof.getBuild().getRetailCrc(),16));
   System.out.println(Arrays.toString(proof.getWideRow()));
 }
}
