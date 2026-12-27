package net.minecraft.client.renderer.block.model;
import net.minecraft.core.Direction;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
public class BakedQuad {
 private final int[] a;private final int c;private final Direction d;private final TextureAtlasSprite s;private final boolean b;
 public BakedQuad(int[] a,int c,Direction d,TextureAtlasSprite s,boolean b){this.a=a;this.c=c;this.d=d;this.s=s;this.b=b;}
 public int[] m_111303_(){return a;}
 public boolean m_111304_(){return c>=0;}
 public int m_111305_(){return c;}
 public Direction m_111306_(){return d;}
 public boolean m_111307_(){return b;}
 public TextureAtlasSprite m_173410_(){return s;}
}
