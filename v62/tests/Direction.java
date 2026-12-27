package net.minecraft.core;
public enum Direction{
 NORTH,SOUTH,EAST,WEST,UP,DOWN;
 public enum Axis{X,Y,Z}
 public Axis m_122434_(){return this==EAST||this==WEST?Axis.X:this==UP||this==DOWN?Axis.Y:Axis.Z;}
 public Direction m_122424_(){return switch(this){case NORTH->SOUTH;case SOUTH->NORTH;case EAST->WEST;case WEST->EAST;case UP->DOWN;case DOWN->UP;};}
 public Direction m_122427_(){return switch(this){case NORTH->EAST;case EAST->SOUTH;case SOUTH->WEST;case WEST->NORTH;default->throw new IllegalArgumentException();};}
 public Direction m_122428_(){return m_122427_().m_122424_();}
}
