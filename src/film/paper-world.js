// Each leaf belongs to one roster record. The stack opens into a fixed 40 × 25 field.
function makePaperWorld(papers, cases) {
  const level = p => p.main ? 3 : p.serious ? 2 : p.any ? 1 : 0;
  const sorted = [...papers].sort((a, b) => level(b) - level(a) || a.id.localeCompare(b.id));
  const positions = new Map(sorted.map((p, i) => [p.id, i]));
  const features = new Map(cases.map((c, i) => [c.id, i]));
  const paintOrder = [...papers].sort((a, b) =>
    (features.has(a.id) ? 5 - features.get(a.id) : 0) -
    (features.has(b.id) ? 5 - features.get(b.id) : 0));
  const leaves = paintOrder.map((p, i) => {
    const rank = positions.get(p.id);
    return {paper: p, rank, depth: i / (papers.length - 1),
            column: Math.floor(rank / 25), row: rank % 25, feature: features.get(p.id)};
  });
  const tones = ['#f8f5e9', '#fffdf5', '#f0ebdc', '#f9f5e9', '#f3efe2'];
  function atlas(leaf) {
    return {x: 570 + leaf.column * 16.1, y: 103 + leaf.row * 17.35};
  }
  function sheet(ctx, w, h, bow) {
    const l = -w/2, r = w/2, a = -h/2, b = h/2;
    ctx.beginPath();
    ctx.moveTo(l, a);
    ctx.quadraticCurveTo(0, a - bow, r, a + bow * .15);
    ctx.lineTo(r, b);
    ctx.quadraticCurveTo(w * .04, b - bow, l, b - bow * .34);
    ctx.closePath();
  }
  // A bibliographic cover, typeset from the featured paper's actual citation.
  function cover(ctx, item) {
    M.text(ctx, item.journal, -98, -125, 13, {family:'Newsreader', weight:520, color:'#345d51'});
    M.line(ctx, -98,-112,96,-112,'#477464',1.1);
    ctx.font='530 30px Newsreader';
    const longest=Math.max(...item.cover.map(line=>ctx.measureText(line).width));
    const titleSize=Math.min(30, 30*196/longest);
    item.cover.forEach((line, i) =>
      M.text(ctx, line, -98, -60+i*(titleSize+2), titleSize, {family:'Newsreader', weight:530}));
    M.text(ctx, item.author, -98, 51, 13, {weight:530, color:'#3f5146'});
    M.line(ctx, -98,76,97,76,'#abb8a9',.65);
    // Printed column texture. No invented body text or data.
    for (let col=0; col<2; col++) {
      const x=-97+col*101;
      ctx.fillStyle='#9eab9b';
      for (let row=0; row<6; row++) ctx.fillRect(x,88+row*5.2, row===5 ? 49 : 87-(row%3)*3, .85);
    }
    M.text(ctx, item.id, -98, 142, 9.3, {color:'#405d50'});
  }
  function draw(ctx, t, unfold, threshold, previous, change, vanish) {
    if (vanish >= 1) return;
    ctx.save();
    ctx.globalAlpha = 1-vanish;
    const alpha = ctx.globalAlpha;
    for (let i=0; i<leaves.length; i++) {
      const leaf=leaves[i], q=leaf.depth, at=atlas(leaf);
      const phase=Math.min(1,Math.max(0,(unfold-.17*(1-q))/.83));
      const f=phase*phase*(3-2*phase);
      const drift=Math.sin(t*.50+q*5.8)*11;
      const fan=Math.sin(q*Math.PI);
      const cx=1053-222*q + 28*fan + drift;
      const cy=228+114*q-53*fan + 7*Math.cos(q*5.5+t*.44);
      const angle=M.lerp(.36-.69*q+.052*Math.sin(t*.48+q*6.2),0,f);
      const w=M.lerp(250+29*fan,11.2,f);
      const h=M.lerp(331+24*fan,14.2,f);
      const x=M.lerp(cx,at.x,f)+Math.sin(f*Math.PI)*(leaf.column-19)*1.6;
      const y=M.lerp(cy,at.y,f)-Math.sin(f*Math.PI)*(22+fan*22);
      const cur=level(leaf.paper)>=threshold, prev=level(leaf.paper)>=previous;
      const ink= M.lerp(Number(prev),Number(cur),M.ease(change,leaf.column*.008,leaf.column*.008+.64));
      if (f>.995) {
        ctx.fillStyle='#d7d9cb';
        ctx.fillRect(x-w/2,y-h/2,w,h);
        if (ink>0) {
          ctx.globalAlpha=alpha*ink;
          ctx.fillStyle='#a54731';
          ctx.fillRect(x-w/2,y-h/2,w,h);
          ctx.globalAlpha=alpha;
        }
        ctx.fillStyle=ink>.5?'#edd1b3':'#f7f5e9';
        ctx.fillRect(x-w*.29,y-h*.18,w*.54,1);
        continue;
      }
      ctx.save();
      ctx.translate(x,y);ctx.rotate(angle);
      // During the second read, the top leaf lifts to expose the citation beneath it.
      const turn=leaf.feature===0 ? 1.85*(1-f)*M.ease(t,2.75,5.30)*(1-M.ease(t,7.1,9.7)) : 0;
      if (turn>0) {
        ctx.translate(-w*.5,0);
        ctx.transform(Math.cos(turn),-.12*Math.sin(turn),0,1,0,-12*Math.sin(turn));
        ctx.translate(w*.5,0);
      }
      sheet(ctx,w,h,(1-f)*(7+8*fan));
      ctx.fillStyle=tones[Math.floor(i/8)%tones.length];ctx.fill();
      ctx.strokeStyle=i%18===0?'#628176':'#a6b0a0';
      ctx.lineWidth=(1-f)*(i%18===0?.83:.42)+.2;ctx.stroke();
      if (leaf.feature!==undefined && w>45 && turn<Math.PI/2) {
        ctx.save();ctx.clip();ctx.scale(w/250,h/331);
        cover(ctx,cases[leaf.feature]);ctx.restore();
      }
      if (f>.52) {
        ctx.globalAlpha=alpha*ink*M.ease(f,.52,1);
        sheet(ctx,w,h,(1-f)*(7+8*fan));
        ctx.fillStyle='#a54731';ctx.fill();
      }
      ctx.restore();
    }
    ctx.restore();
  }
  return {draw, location: id => atlas(leaves.find(l => l.paper.id===id))};
}
