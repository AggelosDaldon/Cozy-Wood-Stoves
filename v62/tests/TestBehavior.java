package com.daldon.cozywoodstoves.v60;
import net.minecraft.core.*;import net.minecraft.world.level.*;import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.*;import net.minecraft.world.level.block.state.properties.*;
import io.github.samispoggers.functional_stoves.block.*;
import com.daldon.cozywoodstoves.stoves.ConnectedFireplaceBlock;
public class TestBehavior{
 static BlockState stove(Block b,Direction d,int stage){
  BlockState s=new BlockState(b);
  s.m_61124_(AbstractStoveBlock.FACING,d);
  s.m_61124_(AbstractStoveBlock.LIT,stage>0);
  s.m_61124_(AbstractStoveBlock.FIRE_STAGE,stage);return s;
 }
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args){
  // Supply minimal stand-ins for game-initialized static fields.
  AbstractStoveBlock.FACING=new DirectionProperty();
  AbstractStoveBlock.LIT=new BooleanProperty();
  AbstractStoveBlock.FIRE_STAGE=new IntegerProperty();
  Blocks.f_50016_=new Block();
  ConnectedFireplaceBlock stove=new ConnectedFireplaceBlock(null);
  Level l=new Level();BlockPos p=new BlockPos(0,0,0);
  l.put(p,stove(stove,Direction.NORTH,2));
  l.put(new BlockPos(-1,0,0),stove(stove,Direction.NORTH,1));
  l.put(new BlockPos(1,0,0),stove(stove,Direction.NORTH,2));
  l.put(new BlockPos(2,0,0),stove(stove,Direction.SOUTH,2));
  l.put(new BlockPos(3,0,0),stove(stove,Direction.NORTH,2));
  check(Hearth.row(l,p).size()==3,"Connected row must stop at different facing");
  check(Hearth.row(l,new BlockPos(1,0,0)).size()==3,"Connected row must work from either end");
  check(Smoke.trace(l,new BlockPos(0,1,0),Direction.DOWN)==2,"High fire");
  check(Smoke.trace(l,new BlockPos(-1,1,0),Direction.DOWN)==1,"Low fire");
  check(Smoke.trace(l,new BlockPos(4,1,0),Direction.DOWN)==0,"No source");
  check(Smoke.amount(2)>Smoke.amount(1)&&Smoke.amount(0)==0&&Smoke.velocity(2)>Smoke.velocity(1)&&Smoke.interval(2)<Smoke.interval(1),"Smoke must fall as fire stage decreases");
  for(boolean tall:new boolean[]{false,true})for(boolean frame:new boolean[]{false,true}){
   double[] r=MantelBlock.pieces(tall,frame)[0];
   check(r[1]==(tall?8:0)&&r[4]==r[1]+3&&r[0]==0&&r[3]==16&&r[2]==(frame?10:0)&&r[5]==16,"Exact roof contact");
  }
  System.out.println("Connected three-fireplace row stops at different facing; all smoke stages and flush mantel dimensions verified.");
 }
}
