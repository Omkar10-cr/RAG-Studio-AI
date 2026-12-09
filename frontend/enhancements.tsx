import { createRoot, type Root } from "react-dom/client";
import { Component, type ReactNode } from "react";
import { BookOpen, ArrowUpRight } from "lucide-react";
import { BeamsBackground } from "@/components/ui/beams-background";
import { InkwellScrollComic } from "@/components/ui/inkwell-scroll-comic";
import "@fontsource/poppins/latin-400.css";
import "@fontsource/poppins/latin-500.css";
import "@fontsource/poppins/latin-600.css";
import "@fontsource/poppins/latin-700.css";
import "@/styles/globals.css";

const captions=["Chapter I. Every answer starts with a question and a collection of documents.","Indexing turns long documents into searchable passages.","Retrieval selects the evidence most relevant to the question.","Query expansion, fusion and routing can uncover stronger matches.","Corrective and adaptive retrieval check whether evidence is sufficient.","The final answer should point back to its evidence. Explore the 17 chapters in RAG Studio."];
class Boundary extends Component<{children:ReactNode},{failed:boolean}>{
  state={failed:false}; static getDerivedStateFromError(){return {failed:true};}
  render(){return this.state.failed?<p role="status">The interactive guide could not load. The course map is still available.</p>:this.props.children;}
}
const beam=document.getElementById("beam-root");
let beamRoot:Root|undefined;
function draw(){if(!beam)return;beamRoot??=createRoot(beam);beamRoot.render(<BeamsBackground className="!h-full !min-h-0" intensity="medium" paused={document.documentElement.dataset.motion==="off"}/>);beam.classList.add("react-ready");}
draw();window.addEventListener("rag:motion",draw);
const guide=document.getElementById("guide-root");
let guideRoot:Root|undefined;
function openGuide(){
  if(!guide||guideRoot)return;
  guideRoot=createRoot(guide);
  guideRoot.render(<Boundary><div className="flex items-center gap-2 px-3 py-2 text-sm text-slate-300"><BookOpen size={16}/> A visual introduction to retrieval-augmented generation <a className="ml-auto inline-flex items-center gap-1" href="https://github.com/langchain-ai/rag-from-scratch" target="_blank" rel="noreferrer">Course source <ArrowUpRight size={14}/></a></div><InkwellScrollComic height="min(70svh, 680px)" name="RAG Studio" captions={captions} outro="The next chapter starts with a question." cta={{label:"Start exploring",href:"#course-map"}}/></Boundary>);
}
window.addEventListener("rag:guide",openGuide);
if (!document.getElementById("guidePanel")?.hidden) openGuide();
window.addEventListener("rag:guide-close",()=>{guideRoot?.unmount();guideRoot=undefined;});
document.documentElement.dataset.react="ready";
