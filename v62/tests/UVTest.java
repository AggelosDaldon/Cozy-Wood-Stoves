package com.daldon.cozywoodstoves.v60;
import net.minecraft.core.Direction;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import java.util.*;
public class UVTest{
 static double range(int[] v,int slot){
  double min=10,max=-10;
  for(int i=0;i<4;i++){float x=Float.intBitsToFloat(v[8*i+slot]);min=Math.min(min,x);max=Math.max(max,x);}
  return max-min;
 }
 public static void main(String[] args){
  Map<Direction,List<BakedQuad>> source=new EnumMap<>(Direction.class);
  for(Direction f:Direction.values()){
   BakedQuad q=FacingRenderer.fallback(new TextureAtlasSprite(),f);
   if(!FacingRenderer.full(q,f))throw new AssertionError("Bad face "+f);
   source.put(f,List.of(q));
  }
  int count=0;
  for(Direction d:List.of(Direction.NORTH,Direction.SOUTH,Direction.EAST,Direction.WEST)){
   List<BakedQuad> list=new ArrayList<>();
   FacingRenderer.box(list,source,d,0,2.2,0,1.5,21,16);
   FacingRenderer.box(list,source,d,0,21,0,16,24,16);
   FacingRenderer.box(list,source,d,0,2.2,-6,2,21,0);
   for(BakedQuad q:list){
    int n=FacingRenderer.axis(q.m_111306_()),a=FacingRenderer.first(n),b=FacingRenderer.second(n);
    int[] v=q.m_111303_();
    double du=range(v,4),dv=range(v,5),x=range(v,a),y=range(v,b);
    if(Math.abs(x-du)>1e-5||Math.abs(y-dv)>1e-5||du>1.00001||dv>1.00001)throw new AssertionError(d+" "+q.m_111306_()+" UV stretch");
    for(int i=0;i<4;i++)for(int k=4;k<=5;k++){
     float val=Float.intBitsToFloat(v[i*8+k]);if(val<-.00001||val>1.00001)throw new AssertionError("Outside sprite");
    }
    count++;
   }
  }
  System.out.println("UV scale verified for "+count+" tiled faces in all four fireplace orientations.");
 }
}
