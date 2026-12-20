import java.nio.file.*;
/** Reuses the v55 collision generator, changing only style 1 shapes. */
public class TallShape57 {
 public static void main(String[] args)throws Exception{
  Path out=Path.of(args[1]).resolve(StoveCollectionPatch55.NEW_CLASS+".class");Files.createDirectories(out.getParent());Files.write(out,StoveCollectionPatch55.generateSubclass(Path.of(args[0])));
 }
}
