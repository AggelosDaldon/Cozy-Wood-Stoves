package net.minecraft.world.level.block.state;
import java.util.*;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.properties.*;
public class BlockState{
 private final Block block;private final Map<Property,Comparable> p=new HashMap<>();
 public BlockState(Block b){block=b;}public Block m_60734_(){return block;}
 public Comparable m_61143_(Property prop){return p.get(prop);}
 public Object m_61124_(Property prop,Comparable v){p.put(prop,v);return this;}
}
