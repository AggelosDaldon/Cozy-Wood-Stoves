package net.minecraft.world.level;
import java.util.*;
import net.minecraft.core.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.*;
public class Level implements LevelAccessor,BlockAndTintGetter{
 public boolean f_46443_;private final Map<BlockPos,BlockState> map=new HashMap<>();
 public void put(BlockPos p,BlockState s){map.put(p,s);}
 public BlockState m_8055_(BlockPos p){return map.getOrDefault(p,new BlockState(Blocks.f_50016_));}
 public boolean m_46805_(BlockPos p){return true;}
}
