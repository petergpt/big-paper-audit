const caseTitles = [
  {id:"10.1073/pnas.2204892120", title:"The global biomass of wild mammals", author:"Greenspoon et al., 2023", journal:"PNAS", draw:drawEcology},
  {id:"10.1257/aer.20130954", title:"The Next Generation of the Penn World Table", author:"Feenstra, Inklaar & Timmer, 2015", journal:"American Economic Review", draw:drawEconomics},
  {id:"10.1017/s0003055417000144", title:"How the Chinese Government Fabricates Social Media Posts for Strategic Distraction, Not Engaged Argument", author:"King, Pan & Roberts, 2017", journal:"American Political Science Review", draw:drawSocial},
  {id:"10.1016/j.chempr.2016.09.010", title:"Computational Screening of All Stoichiometric Inorganic Materials", author:"Davies et al., 2016", journal:"Chem", draw:drawMaterials},
  {id:"10.1126/sciadv.aav1784", title:"Evidence for a large exomoon orbiting Kepler-1625b", author:"Teachey & Kipping, 2018", journal:"Science Advances", draw:drawAstronomy}
];

function makeSequence(data) {
  const {ink, muted, rust, green, bg} = M.c;
  const plot = makePaperPlot(data.papers, caseTitles);
  const times = new Map(data.openingSync.cues.map(c => [c.text.toLowerCase(), c.seconds]));
  const cueNames = ["we audited", "gpt-6.2 astra", "about seven thousand", "seven dollars per paper",
                    "about eighty-five", "nearly half", "in ninety-seven", "here are five examples"];
  const cue = cueNames.map(name => times.get(name));
  if (cue.some((at, i) => !Number.isFinite(at) || (i > 0 && at <= cue[i - 1]))) {
    throw new Error("Opening narration is missing an ordered word cue.");
  }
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

  function hero(ctx, t) {
    serif(ctx, "We audited", 62, 188, 77);
    serif(ctx, data.papers.length.toLocaleString("en-US"), 54, 354, 164, {weight: 452});
    serif(ctx, "papers.", 65, 442, 96);
    const model = M.ease(t, cue[1] - .12, cue[1] + .22) * (1 - M.ease(t, cue[2] - .22, cue[2]));
    const cost = M.ease(t, cue[2], cue[2] + .24);
    ctx.save();
    ctx.globalAlpha *= model;
    M.text(ctx, "GPT-6.2 Astra and Sol", 68, 518, 32, {color: green, weight: 560});
    ctx.restore();
    ctx.save();
    ctx.globalAlpha *= cost;
    M.text(ctx, "About $7,000", 68, 518, 32, {color: green, weight: 560});
    ctx.globalAlpha *= M.ease(t, cue[3] - .10, cue[3] + .18);
    M.text(ctx, "·  $7 per paper", 282, 518, 30, {color: green, weight: 520});
    ctx.restore();
  }
  function result(ctx,stage) {
    const value=stage===0 ? percent+'%' : stage===1 ? 'Nearly half' : String(main);
    if (stage===0) M.text(ctx,'About',72,204,38,{color:muted});
    serif(ctx,value,62,324,stage===1?94:155,{color:rust,weight:450});
    const lines=[['of papers had an error.'], ['of papers had','a serious error.'], ['papers had an error that','undermined a main conclusion.']][stage];
    for (let k=0;k<lines.length;k++) M.text(ctx,lines[k],71,391+49*k,stage===2?30:39,{weight:510});
  }
  function opening(ctx, t) {
    const stages = ["all", "any", "serious", "main", "examples"];
    const cuts = cue.slice(4);
    const stage = 1 + cuts.findLastIndex(at => t >= at);
    const at = stage ? cuts[stage - 1] : 0;
    const progress = stage ? M.ease(t, at, at + .5) : 1;
    plot.draw(ctx, stages[Math.max(0, stage - 1)], stages[stage], progress);

    const enter = stage ? M.ease(t, at, at + .20) : 1;
    const exit = stage < cuts.length ? 1 - M.ease(t, cuts[stage] - .18, cuts[stage]) : 1;
    ctx.save();
    ctx.globalAlpha *= enter * exit;
    if (stage === 0) hero(ctx, t);
    else if (stage < 4) result(ctx, stage - 1);
    else {
      serif(ctx, "Five", 63, 272, 132);
      serif(ctx, "examples", 64, 379, 95);
    }
    ctx.restore();
  }

  function ending(ctx) {
    plot.draw(ctx, "examples", "examples", 1);
    serif(ctx, "Explore the", 64, 207, 72);
    serif(ctx, "evidence.", 62, 315, 104);
    M.text(ctx, "github.com/petergpt/big-paper-audit", 66, 431, 26, {color: green, weight: 570});
  }

  function draw(ctx,i,t,scene) {
    ctx.fillStyle=bg;ctx.fillRect(0,0,1280,720);
    if (!i) opening(ctx,t);
    else if (i<=caseTitles.length) paper(ctx,i,t);
    else ending(ctx);
    const cap=scene.captions.find(c=>c.start<=t && t<c.end);
    if (!cap) return;
    const lines=cap.text.split('\n');
    lines.forEach((s,k)=>M.text(ctx,s,640,659+(k-(lines.length-1)/2)*51,46,
      {family:'SourceSans',weight:600,align:'center',color:ink}));
  }
  return {draw};
}
