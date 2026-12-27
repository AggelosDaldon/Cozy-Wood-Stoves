package net.minecraft.core;
public record BlockPos(int x,int y,int z){
 public int m_123341_(){return x;}public int m_123342_(){return y;}public int m_123343_(){return z;}
 public BlockPos m_121945_(Direction d){return switch(d){case NORTH->new BlockPos(x,y,z-1);case SOUTH->new BlockPos(x,y,z+1);case EAST->new BlockPos(x+1,y,z);case WEST->new BlockPos(x-1,y,z);case UP->new BlockPos(x,y+1,z);case DOWN->new BlockPos(x,y-1,z);};}
}
