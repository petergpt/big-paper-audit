const caseTitles = [
  {id:"10.1073/pnas.2204892120", title:"The global biomass of wild mammals", cover:["The global biomass","of wild mammals"], author:"Greenspoon et al., 2023", journal:"PNAS", draw:drawEcology},
  {id:"10.1257/aer.20130954", title:"The Next Generation of the Penn World Table", cover:["The Next Generation","of the Penn","World Table"], author:"Feenstra, Inklaar & Timmer, 2015", journal:"American Economic Review", draw:drawEconomics},
  {id:"10.1017/s0003055417000144", title:"How the Chinese Government Fabricates Social Media Posts for Strategic Distraction, Not Engaged Argument", cover:["How the Chinese","Government Fabricates","Social Media Posts"], author:"King, Pan & Roberts, 2017", journal:"American Political Science Review", draw:drawSocial},
  {id:"10.1016/j.chempr.2016.09.010", title:"Computational Screening of All Stoichiometric Inorganic Materials", cover:["Computational","Screening of","Inorganic Materials"], author:"Davies et al., 2016", journal:"Chem", draw:drawMaterials},
  {id:"10.1126/sciadv.aav1784", title:"Evidence for a large exomoon orbiting Kepler-1625b", cover:["Evidence for a","large exomoon","orbiting Kepler-1625b"], author:"Teachey & Kipping, 2018", journal:"Science Advances", draw:drawAstronomy}
];

function makeSequence(data) {
  const {ink, muted, rust, green, bg} = M.c;
  const world = makePaperWorld(data.papers, caseTitles);
  const time = Object.fromEntries(data.openingSync.cues.map(c => [c.text.toLowerCase(), c.seconds]));
  const cue = ['we audited','gpt-6.2 astra','at api prices','about eighty-five','nearly half','in ninety-seven','here are five examples'].map(k => time[k]);
  if (cue.some((v,i) => !Number.isFinite(v) || (i && v <= cue[i-1]))) throw new Error('Missing opening voice alignment');
  const count = key => data.papers.filter(p=>p[key]).length;
  const main = count('main'), percent = Math.round(count('any')/data.papers.length*20)*5;
  const serif = (ctx, s, x, y, size, opt={}) => M.text(ctx,s,x,y,size,{family:'Newsreader',weight:435,...opt});
  const paperColor = '#fcfaf3';

  function paper(ctx, i, t, byline=true) {
    const item=caseTitles[i-1], scene=data.scenes[i];
    ctx.fillStyle=paperColor;ctx.fillRect(0,0,1280,720);
    M.text(ctx,scene.name,72,54,27,{color:green,weight:630});
    let size=50;
    // Keep the full printed title legible in the reserved heading area.
    if (i===3) {
      serif(ctx,"How the Chinese Government Fabricates Social Media Posts",70,96,39);
      serif(ctx,"for Strategic Distraction, Not Engaged Argument",70,131,37);
    } else {
      ctx.font='435 '+size+'px Newsreader';
      size=Math.min(size, size*1140/ctx.measureText(item.title).width);
      serif(ctx,item.title,69,111,size);
    }
    item.draw(ctx,Math.max(0,t));
    if (byline) {
      M.text(ctx,item.author+'   ·   '+item.journal,1206,550,24,{color:muted,align:'right',weight:470});
    }
  }

  function hero(ctx,t) {
    // Hold the opening sentence while individual leaves turn behind it.
    serif(ctx,'We audited',62,188,77);
    serif(ctx,data.papers.length.toLocaleString('en-US'),54,354,182,{weight:452});
    serif(ctx,'papers.',65,442,96);
    const model=M.ease(t,cue[1]-.15,cue[1]+.30)*(1-M.ease(t,cue[2]-.22,cue[2]+.10));
    const cost=M.ease(t,cue[2]-.04,cue[2]+.40);
    ctx.save();
    ctx.globalAlpha*=model;
    M.text(ctx,'Second review by GPT-6.2 Astra',68,518,29,{color:green,weight:560});
    ctx.restore();ctx.save();ctx.globalAlpha*=cost;
    M.text(ctx,'About $7,000 at API prices',68,518,33,{color:green,weight:560});
    ctx.restore();
  }
  function result(ctx,stage) {
    const value=stage===0 ? percent+'%' : stage===1 ? 'Nearly half' : String(main);
    if (stage===0) M.text(ctx,'About',72,204,38,{color:muted});
    serif(ctx,value,62,324,stage===1?94:155,{color:rust,weight:450});
    const lines=[['of papers had an error.'], ['of papers had','a serious error.'], ['papers had an error that','undermined a main conclusion.']][stage];
    for (let k=0;k<lines.length;k++) M.text(ctx,lines[k],71,391+49*k,stage===2?32:39,{weight:510});
  }
  function opening(ctx,t,scene) {
    const open=M.ease(t,cue[3]-1.90,cue[3]+.32);
    const stage=t<cue[4]?0:t<cue[5]?1:2;
    const start=cue[stage+3];
    const examples=M.ease(t,cue[6]-.04,cue[6]+.80);
    world.draw(ctx,t,open,stage+1,Math.max(1,stage),t-start,examples);
    const headline=M.ease(t,cue[3]-.67,cue[3]-.13);
    if (headline<1) {
      ctx.save();ctx.globalAlpha=1-headline;hero(ctx,t);ctx.restore();
    }
    if (headline>0) {
      const next=cue[stage+4];
      const exit=1-M.ease(t,next-.22,next);
      const enter=stage===0?1:M.ease(t,start,start+.27);
      ctx.save();ctx.globalAlpha=headline*enter*exit;ctx.translate(0,8*(1-enter));
      result(ctx,stage);ctx.restore();
    }
    if (t>=cue[6]-.04) {
      const at=world.location(caseTitles[0].id);
      const end=scene.frames/data.fps-scene.lead;
      const zoom=M.ease(t,cue[6]-.04,end-.06);
      const scale=.011+zoom*.989;
      const x=M.lerp(at.x,640,zoom), y=M.lerp(at.y,360,zoom);
      ctx.save();
      ctx.translate(x,y);ctx.rotate(-.08*(1-zoom));ctx.scale(scale,scale);ctx.translate(-640,-360);
      ctx.shadowColor='rgba(50,57,43,.17)';ctx.shadowBlur=18*(1-zoom);ctx.fillStyle=paperColor;
      ctx.fillRect(0,0,1280,720);ctx.shadowBlur=0;
      ctx.beginPath();ctx.rect(0,0,1280,720);ctx.clip();paper(ctx,1,0);
      ctx.restore();
    }
  }

  function ending(ctx,t) {
    const end='github.com/petergpt/big-paper-audit';
    // The same measured corpus closes the film. All five featured papers retain their identities.
    ctx.save();ctx.translate(360,152);ctx.scale(.72,.72);
    world.draw(ctx,0,1,4,4,1,0);ctx.restore();
    for (const c of caseTitles) {
      const pos=world.location(c.id);
      ctx.fillStyle=rust;
      ctx.fillRect(360+.72*(pos.x-5.6),152+.72*(pos.y-7.1),8.1,10.3);
    }
    serif(ctx,'Explore the',65,209,76);
    serif(ctx,'evidence.',63,314,110);
    M.text(ctx,end,69,444,38,{color:green,weight:580});
  }
  function example(ctx,i,t,scene) {
    paper(ctx,i,t);
    // One sheet of the dossier exposes its successor during the quiet interval.
    // The change takes place after the result and continues into the next source's lead-in.
    const last = i===caseTitles.length;
    const edge=scene.frames/data.fps-scene.lead;
    const turn=M.ease(t,scene.duration+.21,edge);
    if (turn<=0) return;
    ctx.save();
    const boundary=1280*(1-turn);
    ctx.beginPath();ctx.moveTo(boundary+80*(1-turn),0);ctx.lineTo(1280,0);
    ctx.lineTo(1280,720);ctx.lineTo(boundary-80*turn,720);ctx.closePath();ctx.clip();
    if (last) {ctx.fillStyle=bg;ctx.fillRect(0,0,1280,720);ending(ctx,0);}
    else paper(ctx,i+1,0);
    ctx.restore();
    if (turn<.99) {
      const shade=ctx.createLinearGradient(boundary-26,0,boundary+18,0);
      shade.addColorStop(0,'rgba(99,86,59,0)');shade.addColorStop(.64,'rgba(99,86,59,.12)');shade.addColorStop(1,'rgba(99,86,59,0)');
      ctx.fillStyle=shade;ctx.fillRect(boundary-26,0,44,579);
    }
  }
  function draw(ctx,i,t,scene) {
    ctx.fillStyle=bg;ctx.fillRect(0,0,1280,720);
    if (!i) opening(ctx,t,scene);
    else if (i<=caseTitles.length) example(ctx,i,t,scene);
    else ending(ctx,t);
    const cap=scene.captions.find(c=>c.start<=t && t<c.end);
    if (!cap) return;
    const lines=cap.text.split('\n');
    lines.forEach((s,k)=>M.text(ctx,s,640,659+(k-(lines.length-1)/2)*51,46,
      {family:'SourceSans',weight:600,align:'center',color:ink}));
  }
  return {draw};
}
