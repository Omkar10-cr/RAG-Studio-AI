"use client";
import { useEffect, useRef, type ReactNode } from "react";
import { motion, useReducedMotion } from "motion/react";
import { cn } from "@/lib/utils";

export interface AnimatedGradientBackgroundProps {
  className?: string;
  children?: ReactNode;
  intensity?: "subtle" | "medium" | "strong";
  paused?: boolean;
}
interface Beam { x:number; y:number; width:number; length:number; angle:number; speed:number; opacity:number; hue:number; pulse:number; pulseSpeed:number }
const opacityMap = { subtle: 0.7, medium: 0.85, strong: 1 };
function createBeam(width:number,height:number):Beam {
  return {x:Math.random()*width*1.5-width*.25,y:Math.random()*height*1.5-height*.25,width:30+Math.random()*60,length:height*2.5,angle:-35+Math.random()*10,speed:.6+Math.random()*1.2,opacity:.12+Math.random()*.16,hue:190+Math.random()*70,pulse:Math.random()*Math.PI*2,pulseSpeed:.02+Math.random()*.03};
}
export function BeamsBackground({className,children,intensity="strong",paused=false}:AnimatedGradientBackgroundProps) {
  const canvasRef=useRef<HTMLCanvasElement>(null);
  const beamsRef=useRef<Beam[]>([]);
  const animationFrameRef=useRef(0);
  const reduced=useReducedMotion();
  useEffect(()=>{
    const canvas=canvasRef.current;
    if(!canvas)return;
    const ctx=canvas.getContext("2d");
    if(!ctx)return;
    let width=1,height=1,last=0;
    const still=Boolean(reduced||paused);
    function resetBeam(beam:Beam,index:number,total:number){
      const spacing=width/3;
      beam.y=height+100;beam.x=(index%3)*spacing+spacing/2+(Math.random()-.5)*spacing*.5;
      beam.width=100+Math.random()*100;beam.speed=.5+Math.random()*.4;beam.hue=190+index*70/total;beam.opacity=.2+Math.random()*.1;
    }
    function drawBeam(c:CanvasRenderingContext2D,beam:Beam){
      c.save();c.translate(beam.x,beam.y);c.rotate(beam.angle*Math.PI/180);
      const opacity=beam.opacity*(.8+Math.sin(beam.pulse)*.2)*opacityMap[intensity];
      const gradient=c.createLinearGradient(0,0,0,beam.length);
      for(const [stop,mul] of [[0,0],[.1,.5],[.4,1],[.6,1],[.9,.5],[1,0]])gradient.addColorStop(stop,`hsla(${beam.hue},85%,65%,${opacity*mul})`);
      c.fillStyle=gradient;c.fillRect(-beam.width/2,0,beam.width,beam.length);c.restore();
    }
    function paint(now:number){
      if(!ctx)return;
      const dt=last?Math.min(2,(now-last)/16.67):1;last=now;
      ctx.clearRect(0,0,width,height);ctx.filter="blur(35px)";
      beamsRef.current.forEach((beam,i)=>{if(!still){beam.y-=beam.speed*dt;beam.pulse+=beam.pulseSpeed*dt;if(beam.y+beam.length<-100)resetBeam(beam,i,beamsRef.current.length);}drawBeam(ctx,beam);});
    }
    function animate(now:number){paint(now);animationFrameRef.current=requestAnimationFrame(animate);}
    function stop(){cancelAnimationFrame(animationFrameRef.current);animationFrameRef.current=0;last=0;}
    function start(){stop();if(still||document.hidden){paint(performance.now());return;}animationFrameRef.current=requestAnimationFrame(animate);}
    const resize=()=>{const rect=canvas.getBoundingClientRect();width=Math.max(1,rect.width);height=Math.max(1,rect.height);const dpr=Math.min(window.devicePixelRatio||1,2);canvas.width=Math.round(width*dpr);canvas.height=Math.round(height*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);beamsRef.current=Array.from({length:width<640?15:30},()=>createBeam(width,height));paint(performance.now());};
    const observer=new ResizeObserver(resize);observer.observe(canvas);resize();start();document.addEventListener("visibilitychange",start);
    return()=>{stop();observer.disconnect();document.removeEventListener("visibilitychange",start);};
  },[intensity,paused,reduced]);
  return <div className={cn("relative isolate w-full overflow-hidden bg-neutral-950",className)}>
    <canvas ref={canvasRef} aria-hidden="true" className="pointer-events-none absolute inset-0 h-full w-full" style={{filter:"blur(15px)"}}/>
    <motion.div aria-hidden="true" className="pointer-events-none absolute inset-0 bg-neutral-950/5" animate={reduced||paused?{opacity:.1}:{opacity:[.05,.15,.05]}} transition={reduced||paused?{duration:0}:{duration:10,ease:"easeInOut",repeat:Infinity}} style={{backdropFilter:"blur(12px)"}}/>
    {children&&<div className="relative z-10">{children}</div>}
  </div>;
}
