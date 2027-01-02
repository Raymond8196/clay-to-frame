// SPDX-License-Identifier: GPL-3.0-or-later
// One annotation layer for standalone images, journals and custom comparisons.
const ctfFeedback = (() => {
  const el = name => document.getElementById('ctf-' + name);
  const images = JSON.parse(el('images').textContent);
  // Use the same escaping as urllib.parse.quote in the journal generator.
  const quote = s => encodeURIComponent(s).replace(/[!'()*]/g,c=>'%'+c.charCodeAt(0).toString(16).toUpperCase());
  const src = im => im.image.split('/').map(quote).join('/');
  const byPath = new Map(images.map(im => [new URL(src(im), document.baseURI).href, im]));
  const views = [];
  const local = !!document.querySelector('meta[name="ctf-inbox"][content="local"]');
  const auto = local && !!document.querySelector('meta[name="ctf-sync"][content="auto"]');
  const session = document.querySelector('meta[name="ctf-session"]')?.content;
  const comparing = images.some(im=>im.side==='previous' && im.readonly);
  const edition = comparing ? ':' + images.map(im=>im.sha256).join(':') : '';
  const legacyKey = 'ctf:comments:1:' + location.pathname + edition;
  const storageKey = legacyKey + ':' + el('bar').dataset.edition;
  const limit = 200;
  const i18n = {
    en: {
      start:'Annotate', stop:'View', undo:'Undo', list:'Feedback', viewNotes:'View feedback', limit:'Up to 200 notes per review.',
      compare:'Compare', revise:'Revise this version', drag:'Drag anywhere on the image to compare. Choose “Revise this version” to mark the new render.',
      reviseHint:'Mark the new render. Switch to Compare at any time without losing notes.',
      compared:'You can still drag to compare. Add further notes when the next render is ready.',
      help:'Choose Annotate to mark a detail or comment on the whole image.',
      draw:'Click to pin or drag a box. Choose a quick note or type your own.',
      whole:'Whole image', point:'Point', box:'Region', keys:'Enter to save · Shift + Enter for a new line',
      quick:['Check here','Too big','Too small','Too bright','Too dark','Needs detail'],
      quickHelp:'Pick a shortcut to save', pick:'Choose an image',
      sync:'Saved locally', saving:'Saving…', ready:'Auto-save on this device',
      next:'View or copy your feedback. When done, tell your agent “Ready” in chat.',
      handoff:'Saved locally. Tell your agent “Ready” in chat or paste a copy of your feedback there.',
      retry:'Retry', loading:'Loading feedback…', conflict:'Another tab has newer feedback. Copy yours before reloading.',
      reload:'Load latest', discard:'Replace this tab’s draft with the latest local feedback?',
      draft:'Browser draft', syncDraft:'Save draft locally', copyNow:'Copy notes', at:'Point',
      edit:'Edit', add:'New comment', cancel:'Cancel', save:'Save', close:'Close', show:'Locate',
      prompt:'What would you change?', remove:'Delete', confirm:'Delete this comment?',
      copy:'Copy for agent', export:'Export JSON', send:'Submit feedback',
      offline:'Copy and paste the summary into the agent chat, or attach the JSON file.',
      waiting:'Choose “Submit feedback” when done. The waiting agent will receive all notes.',
      submitting:'Submitting…', submitted:'Feedback submitted', finished:'This review is closed. No chat message needed.',
      unconfirmed:'Submission unconfirmed. The wait may have ended. Copy your notes or check with your agent.',
      closed:'This review has closed or timed out. Copy or export your notes.',
      rejected:'Submission failed. Check the source images and output folder, then retry or copy your notes.',
      resubmit:'Retry submission',
      copied:'Copied. Paste the summary into your agent chat.', manual:'Select and copy the summary below.',
      failed:'Save failed. Retry or copy your notes.',
      volatile:'Drafts only last until you close this page. Copy or export before leaving.',
      stale:'Some draft notes were invalid or over the limit and could not be restored.',
      note:'Visual feedback', coords:'Original image pixels, top-left origin, [left, top, right, bottom).'
    },
    'zh-CN': {
      start:'标注', stop:'查看', undo:'撤销', list:'反馈', viewNotes:'查看反馈', limit:'每次评审最多保存 200 条意见。',
      compare:'新旧对比', revise:'继续修改', drag:'在图上左右拖动对比。点「继续修改」可在新版上标注。',
      reviseHint:'在新版上点选或拖框。随时切回「新旧对比」，意见会保留。',
      compared:'仍可拖动对比。等下一版渲染完成后，就能继续标注。',
      help:'点「标注」可指出细节，也可以直接评价整张图。',
      draw:'点一下或拖框，选一句短评，也可以自己写。',
      whole:'整图评价', point:'标记点', box:'选区', keys:'回车保存 · Shift + 回车换行',
      quick:['这里不对','太大','太小','太亮','太暗','缺少细节'],
      quickHelp:'点击短评直接保存', pick:'选择图片',
      sync:'已存本机', saving:'保存中…', ready:'自动保存到本机',
      next:'点「查看反馈」可核对或复制。完成后回对话说「好了」。',
      handoff:'已存本机。回到对话说「好了」即可，也可以复制反馈后粘贴到对话里。',
      retry:'重试', loading:'正在读取反馈…', conflict:'其他页面有更新。请先复制本页意见，再载入最新反馈。',
      reload:'载入最新', discard:'用本机最新反馈替换这个页面的草稿？',
      draft:'浏览器草稿', syncDraft:'保存草稿到本机', copyNow:'复制反馈', at:'标记点',
      edit:'编辑', add:'添加评论', cancel:'取消', save:'保存评论', close:'关闭', show:'定位',
      prompt:'也可以具体说说想怎么改…', remove:'删除', confirm:'删除这条评论？',
      copy:'复制汇总给 Agent', export:'导出 JSON', send:'提交反馈',
      offline:'复制汇总后粘贴到 Agent 对话中，或直接附上 JSON 文件。',
      waiting:'标完点「提交反馈」，等待中的 Agent 就能收到全部意见。',
      submitting:'提交中…', submitted:'反馈已提交', finished:'本轮评审已结束，无需再发消息。',
      unconfirmed:'未确认提交成功，等待可能已结束。请复制反馈或回到对话确认。',
      closed:'本轮评审已关闭或超时。请复制或导出反馈。',
      rejected:'提交失败。请检查源图和输出目录后重试，或复制反馈。',
      resubmit:'重新提交',
      copied:'已复制，请粘贴到 Agent 对话中。', manual:'请选中下方汇总并复制。',
      failed:'未能同步，请重试或复制反馈。',
      volatile:'当前浏览器无法保存草稿，离开前请复制或导出。',
      stale:'部分草稿格式无效或超出条数限制，未能恢复。',
      note:'画面修改意见', coords:'坐标为原图像素，以左上角为原点，按 [左, 上, 右, 下) 排列。'
    }
  };
  let ui, marking = el('bar').hasAttribute('data-marking'), writing = false, volatile = false;
  let submitting = false, submitted = false;
  let rows = [], skipped = false, undo=null;
  let revision = null, loading = auto, pending = false, error = '', copied = false;
  const dirtyKey = storageKey + ':pending';
  const dialog = el('dialog'), text = el('text');
  function record(im, box, message, kind='box', point) {
    const [w,h] = im.size;
    const pixels = [Math.floor(w*box[0]), Math.floor(h*box[1]), Math.ceil(w*box[2]), Math.ceil(h*box[3])];
    const row = {...im,box,pixels,text:message};
    if (kind==='whole') row.kind=kind;
    if (kind==='point') {
      row.kind=kind;
      row.point=point;
      row.point_pixels=point.map((x,i)=>Math.min(im.size[i]-1,Math.floor(im.size[i]*x)));
    }
    return row;
  }
  try {
    // Read matching drafts from older pages without mixing editions on future writes.
    const key = localStorage.getItem(storageKey) === null ? legacyKey : storageKey;
    const saved = JSON.parse(localStorage.getItem(key) || '[]');
    const draft = auto && JSON.parse(localStorage.getItem(key + ':pending') || 'null');
    const sameEdition = draft && draft.edition === el('images').textContent;
    let matching = 0;
    for (const row of saved) {
      if (key === legacyKey && draft && !sameEdition) break;
      const im = images.find(i => i.image === row?.image && i.sha256 === row.sha256 && i.file === row.file && i.pair === row.pair);
      if (!im || im.readonly || im.previous_sha256 !== row.previous_sha256) continue;
      matching++;
      if (rows.length >= limit) break;
      if (row.kind !== undefined && !['whole','box','point'].includes(row.kind)) continue;
      const b = row.box;
      if (typeof row.text === 'string' && row.text.trim() && row.text.length<=2000 && Array.isArray(b) && b.length === 4 &&
          b.every(x => Number.isFinite(x) && x >= 0 && x <= 1) && b[0]<b[2] && b[1]<b[3]) {
        if (row.kind==='whole' && (b[0]!==0 || b[1]!==0 || b[2]!==1 || b[3]!==1)) continue;
        if (row.kind==='point' && (!Array.isArray(row.point) || row.point.length!==2 ||
            !row.point.every((x,j)=>Number.isFinite(x) && x>=b[j] && x<=b[j+2]))) continue;
        rows.push(record(im,b,row.text,row.kind,row.point));
      }
    }
    skipped = matching > rows.length;
    if (sameEdition && draft.body===payload()) {
      revision=draft.revision;
      pending=true;
    }
  } catch { volatile = true }
  function cache() {
    try {
      localStorage.setItem(storageKey,JSON.stringify(rows));
      if (auto) {
        if (pending) localStorage.setItem(dirtyKey,JSON.stringify({revision,edition:el('images').textContent,body:payload()}));
        else localStorage.removeItem(dirtyKey);
      }
    } catch { volatile=true }
  }
  function change(mutator) {
    undo=rows.slice();
    mutator();
    persist();
  }
  function persist() {
    copied=false;
    skipped=false;
    if (retrySubmission()) error='';
    pending=auto;
    cache();
    refresh();
    if (auto && !error) sync();
  }
  async function post(path, data) {
    const headers={'Content-Type':'application/json'};
    if (session) headers['X-CTF-Session']=session;
    const response=await fetch('/feedback'+path,{method:'POST',headers,
      body:JSON.stringify(data),signal:AbortSignal.timeout?.(path ? 12000 : 120000)});
    if (!response.ok) throw new Error(String(response.status));
    return response.json();
  }
  async function load(discard=false) {
    loading=true;
    error='';
    refresh();
    try {
      const state=await post('/state',{});
      const canonical=state.comments;
      if (!discard && pending && (revision??'')!==state.revision && JSON.stringify(rows)!==JSON.stringify(canonical)) {
        error='conflict';
      } else if (discard || !pending) {
        if (discard || state.revision) { rows=canonical; undo=null }
        // A pre-upgrade browser draft stays local until deliberately saved.
        pending=!discard && !state.revision && !!rows.length;
        revision=state.revision;
        if (pending) error='draft';
        cache();
      } else {
        revision=state.revision;
        if (JSON.stringify(rows)===JSON.stringify(canonical)) pending=false;
        cache();
      }
    } catch (e) { error=e.message==='410'?'closed':'failed' }
    finally {
      loading=false;
      refresh();
      if (pending && !error) sync();
    }
  }
  // A single writer coalesces edits made while a previous save is in flight.
  async function sync() {
    if (!auto || writing || loading || revision===null || !pending) return;
    writing=true;
    error='';
    progress();
    try {
      while (pending) {
        const body=payload();
        const result=await post('/sync',{...JSON.parse(body),revision});
        revision=result.revision;
        pending=body!==payload();
        cache();
      }
    } catch (e) { error=e.message==='410'?'closed':e.message==='409'?'conflict':'failed' }
    finally {
      writing=false;
      if (error==='closed') {
        refresh();
        if (dialog.open && !el('summary').hidden) review();
      } else progress();
    }
  }
  function retrySubmission() { return error==='unconfirmed' || error==='rejected' }
  function progress() {
    const status=error || (submitted?'submitted':submitting?'submitting':loading?'loading':
      auto ? (writing || pending ? 'saving':revision && rows.length?'sync':'ready'):
      copied?'copied':rows.length?'draft':'');
    let hint=comparing ? (marking ? ui.reviseHint : ui.drag) : (marking ? ui.draw : ui.help);
    if(submitted) hint=comparing ? ui.compared : ui.finished;
    else if(submitting) hint='';
    else if(status==='sync') hint=session ? ui.waiting : ui.next;
    el('hint').textContent=[error==='closed' ? '' : hint,volatile ? ui.volatile : '',skipped ? ui.stale : ''].filter(Boolean).join(' ');
    el('sync').textContent=ui[status] || '';
    el('sync').dataset.state=error?'error':status==='sync' || submitted?'ok':'';
    el('retry').hidden=!error || error==='closed';
    el('retry').textContent=retrySubmission()?ui.resubmit:error==='conflict'?ui.reload:error==='draft'?ui.syncDraft:ui.retry;
    el('share').hidden=!rows.length || (auto && !error);
    el('share').textContent=ui.copyNow;
    for (const button of [el('submit'),el('send')]) {
      button.hidden=!session || submitted || !!error || (comparing && !marking && !rows.length);
      button.disabled=status!=='sync';
      button.textContent=submitting ? ui.submitting : ui.send;
    }
    if (dialog.open && !el('summary').hidden && auto) {
      el('status').textContent=!el('fallback').hidden ? ui.manual : copied ? ui.copied :
        status==='sync' ? (session ? ui.waiting : ui.handoff) : ui[status] || '';
    }
  }
  el('retry').onclick=()=>{
    if (error==='closed') return;
    if (retrySubmission()) return submit();
    if (error==='conflict') { if (confirm(ui.discard)) load(true); return }
    error='';
    if (revision===null || !pending) load(); else sync();
  };
  window.addEventListener('beforeunload',e=>{
    if (submitting || (auto && pending && !error)) { e.preventDefault(); e.returnValue='' }
  });
  function node(tag, cls, str) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (str != null) n.textContent = str;
    return n;
  }
  function title(row) {
    const label=row.label || [row.scene,row.cam,row.round?'#'+row.round:'',row.stage].filter(Boolean).join(' · ');
    if (row.side==='image' || row.side==='reference') {
      const zh=ui===i18n['zh-CN'];
      return (row.side==='reference'?(zh?'参考图':'Reference'):(zh?'评审图':'Image'))+' · '+label;
    }
    return label || row.file;
  }
  function summary() {
    return [ui.note + ' · ' + document.title, ui.coords, ...rows.map((r,i) =>
      '\n' + (i+1) + '. ' + title(r) + '\n' + r.file + ' (' + r.size.join(' × ') + ') [' + r.pixels.join(', ') + ']' +
      (r.kind==='point'?' '+ui.at+' ['+r.point_pixels.join(', ')+']':r.kind==='whole'?' '+ui.whole:'') +
      (r.pair ? '\n↔ ' + r.pair : '') + '\n' + r.text)].join('\n');
  }
  function payload() { return JSON.stringify({version:1, comments:rows},null,2) }
  function preview(r, width, height) {
    const [l,t,right,bottom] = r.box;
    const ratio = (right-l)*r.size[0]/((bottom-t)*r.size[1]);
    const frame = node('div','ctf-crop');
    const w = Math.min(width, height*ratio);
    frame.style.width = w+'px';
    frame.style.height = w/ratio+'px';
    const img = node('img');
    img.alt = '';
    img.src = src(r);
    Object.assign(img.style,{width:100/(right-l)+'%',height:100/(bottom-t)+'%',
      left:-100*l/(right-l)+'%',top:-100*t/(bottom-t)+'%'});
    frame.append(img);
    if (r.kind==='point') {
      const cross=node('span','ctf-pin','+');
      Object.assign(cross.style,{left:(r.point[0]-l)/(right-l)*100+'%',top:(r.point[1]-t)/(bottom-t)*100+'%',
        transform:'translate(-50%,-50%)',borderRadius:'100%',pointerEvents:'none'});
      frame.append(cross);
    }
    return frame;
  }
  // The image element may be letterboxed (journal) or translated and scaled (comparison).
  function geometry(img) {
    const rect = img.getBoundingClientRect();
    const scale = Math.min(rect.width/img.naturalWidth,rect.height/img.naturalHeight);
    const width = scale*img.naturalWidth, height = scale*img.naturalHeight;
    return {width,height, left:rect.left+(rect.width-width)/2, top:rect.top+(rect.height-height)/2};
  }
  function place(box, coords, image, viewport) {
    const [l,t,r,b] = coords;
    Object.assign(box.style,{left:image.left-viewport.left+l*image.width+'px',
      top:image.top-viewport.top+t*image.height+'px', width:(r-l)*image.width+'px',height:(b-t)*image.height+'px'});
  }
  function bind(img, reveal) {
    if (views.some(v=>v.img===img)) return;
    if (!reveal) reveal = row=>{
      if (current()?.image!==row.image) return false;
      img.dispatchEvent(new CustomEvent('ctf-reveal',{bubbles:true}));
      return true;
    };
    const area = node('div','ctf-layer');
    const parent = img.parentElement;
    if (getComputedStyle(parent).position==='static') parent.style.position='relative';
    img.classList.add('ctf-target');
    parent.append(area);
    let drag;
    const current = () => byPath.get(img.src);
    function paint() {
      area.hidden = !marking || loading || submitting || submitted || error==='closed';
      drag = null;
      area.replaceChildren();
      if (area.hidden || !img.complete || !img.naturalWidth || !current()) return;
      const image = geometry(img), viewport = area.getBoundingClientRect();
      rows.forEach((r,i) => {
        if (r.image !== current().image) return;
        const box = node('div','ctf-box');
        if (r.kind==='point') {
          box.classList.add('ctf-point');
          place(box,[...r.point,...r.point],image,viewport);
        } else {
          if (r.kind==='whole') box.classList.add('ctf-whole');
          place(box,r.box,image,viewport);
        }
        const pin = node('span','ctf-pin',i+1);
        pin.tabIndex = 0;
        pin.setAttribute('role','button');
        pin.setAttribute('aria-label',ui.edit+' '+(i+1)+' · '+r.text);
        pin.title = r.text;
        pin.onclick = () => edit(r,i);
        pin.onkeydown = e => {
          if (e.key==='Enter' || e.key===' ') { e.preventDefault(); edit(r,i) }
        };
        const left=parseFloat(box.style.left), top=parseFloat(box.style.top);
        const offset=r.kind==='point'?-12:-1;
        pin.style.left=Math.max(0,Math.min(viewport.width-24,left+offset))-left+'px';
        pin.style.top=Math.max(0,Math.min(viewport.height-24,top+offset))-top+'px';
        if (left+parseFloat(box.style.width)<0 || top+parseFloat(box.style.height)<0 ||
            left>viewport.width || top>viewport.height) return;
        box.append(pin);
        area.append(box);
      });
    }
    function point(e, image, viewport) {
      const clamp = (n,a,b) => Math.min(b, Math.max(a,n));
      return [clamp((clamp(e.clientX,viewport.left,viewport.right)-image.left)/image.width,0,1),
              clamp((clamp(e.clientY,viewport.top,viewport.bottom)-image.top)/image.height,0,1)];
    }
    area.onclick = e => {e.preventDefault(); e.stopPropagation()};
    area.onpointerdown = e => {
      if (!e.isPrimary || e.button!==0 || e.target!==area || !img.complete || !img.naturalWidth || !current()) return;
      const image=geometry(img), viewport=area.getBoundingClientRect();
      if (e.clientX<image.left || e.clientX>image.left+image.width ||
          e.clientY<image.top || e.clientY>image.top+image.height) return;
      e.preventDefault();
      area.setPointerCapture(e.pointerId);
      const draft=node('div','ctf-box ctf-draft');
      area.append(draft);
      drag={id:e.pointerId,image,viewport,start:point(e,image,viewport),draft,im:current()};
    };
    area.onpointermove = e => {
      if (!drag || drag.id!==e.pointerId) return;
      const [a,b]=drag.start, [x,y]=point(e,drag.image,drag.viewport);
      drag.box=[Math.min(a,x),Math.min(b,y),Math.max(a,x),Math.max(b,y)];
      place(drag.draft,drag.box,drag.image,drag.viewport);
    };
    area.onpointerup = e => {
      if (!drag || drag.id!==e.pointerId) return;
      area.onpointermove(e);
      const {box,image,im,draft,start}=drag;
      drag=null;
      draft.remove();
      if (im!==current()) return;
      const dx=(box[2]-box[0])*image.width, dy=(box[3]-box[1])*image.height;
      if (rows.length >= limit) return alert(ui.limit);
      if (Math.max(dx,dy)<6) {
        const [x,y]=start, half=.075*Math.min(...im.size);
        const w=half/im.size[0], h=half/im.size[1];
        const around=[Math.max(0,x-w),Math.max(0,y-h),Math.min(1,x+w),Math.min(1,y+h)];
        edit(record(im,around,'','point',start),-1);
      } else if (dx>=3 && dy>=3) edit(record(im,box,''),-1);
    };
    area.onlostpointercapture = area.onpointercancel = () => {
      if (drag) { drag.draft.remove(); drag=null }
    };
    document.addEventListener('keydown',e=>{
      if (e.key==='Escape' && drag) {
        if (area.hasPointerCapture?.(drag.id)) area.releasePointerCapture(drag.id);
        area.onpointercancel();
      }
    });
    new ResizeObserver(paint).observe(parent);
    img.addEventListener('load',paint);
    img.addEventListener('error',paint);
    views.push({img,paint,reveal,current});
    paint();
    return paint;
  }
  function refresh() {
    ui = /^zh/i.test(document.documentElement.lang) ? i18n['zh-CN'] : i18n.en;
    el('lang').hidden=!!document.getElementById('language');
    el('lang').textContent=ui===i18n.en?'中文':'English';
    el('whole').textContent=ui.whole;
    const locked=loading || submitting || submitted;
    const readOnly=locked || error==='closed';
    el('whole').disabled=readOnly;
    el('mode').disabled=readOnly;
    el('mode').textContent=comparing ? ui.revise : ui.start;
    el('view').textContent=comparing ? ui.compare : ui.stop;
    el('whole').hidden=comparing && !marking;
    el('view').disabled=readOnly;
    el('view').setAttribute('aria-pressed',String(!marking));
    el('undo').textContent=ui.undo;
    el('undo').hidden=!undo || readOnly;
    el('mode').setAttribute('aria-pressed',String(marking));
    el('open').textContent=ui.viewNotes+' · '+rows.length;
    el('open').disabled=locked || !rows.length;
    el('open').hidden=comparing && !marking && !rows.length;
    progress();
    dialog.querySelectorAll('[data-msg]').forEach(n => n.textContent=ui[n.dataset.msg]);
    views.forEach(v=>v.paint());
  }
  function mode(on) {
    marking=on;
    document.documentElement.classList.toggle('ctf-marking',on);
    if (on) document.dispatchEvent(new Event('ctf-marking'));
    document.dispatchEvent(new Event('ctf-mode-change'));
    refresh();
  }
  function open(editing) {
    el('edit').hidden=!editing;
    el('summary').hidden=editing;
    dialog.setAttribute('aria-labelledby',editing?'ctf-heading':'ctf-title');
    if (!dialog.open) dialog.showModal();
  }
  function remove(i,back=true) {
    if (!confirm(ui.confirm)) return;
    change(()=>rows.splice(i,1));
    if (back && rows.length) review(); else dialog.close();
  }
  function edit(r,i,options=[]) {
    const back=dialog.open;
    const done=()=>back ? review() : dialog.close();
    el('heading').textContent=i<0?ui[r.kind || 'box']:ui.edit+' #'+(i+1);
    el('delete').hidden=i<0;
    el('delete').onclick=()=>remove(i,back);
    const chooser=el('chooser');
    chooser.hidden=options.length<2;
    chooser.setAttribute('aria-label',ui.pick);
    chooser.replaceChildren(...options.map(im=>new Option(title(im))));
    function renderPreview() {
      el('label').hidden=!chooser.hidden;
      el('label').textContent=title(r);
      el('preview').replaceChildren(preview(r,Math.min(470,innerWidth*.78),Math.min(165,innerHeight*.23)));
    }
    chooser.onchange=()=>{
      r=record(options[chooser.selectedIndex],[0,0,1,1],'','whole');
      renderPreview();
    };
    renderPreview();
    const quick=el('quick');
    quick.replaceChildren();
    if (i<0) for (const msg of ui.quick) {
      const button=node('button','',msg);
      button.type='button';
      button.title=ui.quickHelp;
      button.onclick=()=>{
        text.value=msg;
        el('edit').requestSubmit();
      };
      quick.append(button);
    }
    text.value=r.text;
    text.placeholder=ui.prompt;
    text.setAttribute('aria-label',ui.prompt);
    text.oninput=()=>{
      el('save').disabled=!text.value.trim();
      el('quick-help').hidden=quick.hidden=i>=0 || !!text.value.trim();
    };
    text.oninput();
    el('cancel').onclick=done;
    el('edit').onsubmit=e=>{
      e.preventDefault();
      if (!text.value.trim()) return;
      change(()=>{
        const note={...r,text:text.value.trim()};
        if (i<0) rows.push(note); else rows[i]=note;
      });
      done();
    };
    open(true);
    if (!matchMedia('(pointer:coarse)').matches || i>=0) text.focus();
  }
  function review() {
    copied=false;
    el('title').textContent=ui.list+' · '+rows.length;
    el('rows').replaceChildren();
    rows.forEach((r,i)=>{
      const item=node('div','ctf-item'), info=node('div'), actions=node('div','ctf-row');
      const action=(name,fn)=>{
        if (error==='closed') return;
        const b=node('button','',ui[name]);
        b.onclick=fn;
        actions.append(b);
      };
      action('show',()=>{
        dialog.close();
        mode(true);
        const view=views.find(v=>v.reveal(r));
        if (view) {
          view.paint();
          view.img.parentElement.scrollIntoView({block:'center'});
        }
      });
      action('edit',()=>edit(r,i));
      action('remove',()=>remove(i));
      info.append(node('small','',(i+1)+' · '+ui[r.kind || 'box']+' · '+title(r)),node('div','comment',r.text),actions);
      item.append(preview(r,innerWidth<640?66:86,72),info);
      el('rows').append(item);
    });
    el('status').textContent=ui.offline;
    el('fallback').hidden=true;
    el('copy').classList.toggle('primary',!session || !!error);
    open(false);
    progress();
  }
  el('copy').onclick=async()=>{
    const value=summary();
    try {
      await navigator.clipboard.writeText(value);
      el('fallback').hidden=true;
      el('status').textContent=ui.copied;
      copied=true;
      progress();
    } catch {
      if (!dialog.open) review();
      el('status').textContent=ui.manual;
      const f=el('fallback');
      f.value=value;
      f.hidden=false;
      f.focus();
      f.select();
    }
  };
  el('export').onclick=()=>{
    const url=URL.createObjectURL(new Blob([payload()],{type:'application/json'}));
    const a=node('a');
    a.download='claytoframe-feedback.json';
    a.href=url;
    a.click();
    setTimeout(()=>URL.revokeObjectURL(url),30000);
  };
  async function submit() {
    if (!session || (!retrySubmission() && el('submit').disabled) || !rows.length) return;
    if (dialog.open) dialog.close();
    error='';
    submitting=true;
    refresh();
    try {
      await post('',{revision});
      submitted=true;
      document.documentElement.classList.add('ctf-submitted');
      if (comparing) mode(false);
      document.dispatchEvent(new Event('ctf-submitted'));
    } catch (e) {
      error=e.message==='409'?'conflict':e.message==='410'?'closed':
        ['400','500'].includes(e.message)?'rejected':'unconfirmed';
    }
    finally { submitting=false; refresh() }
  }
  el('submit').onclick=el('send').onclick=submit;
  text.onkeydown=e=>{
    if (!e.shiftKey && e.key==='Enter' && !e.isComposing && e.keyCode!==229) {
      e.preventDefault();
      el('edit').requestSubmit();
    }
  };
  el('mode').onclick=()=>mode(true);
  el('view').onclick=()=>mode(false);
  el('undo').onclick=()=>{
    if (!undo) return;
    rows=undo;
    undo=null;
    persist();
  };
  el('lang').onclick=()=>{
    document.documentElement.lang=ui===i18n.en?'zh-CN':'en';
    refresh();
  };
  el('share').onclick=()=>el('copy').click();
  el('whole').onclick=()=>{
    if (rows.length>=limit) return alert(ui.limit);
    if (!marking) mode(true);
    const visible=views.filter(v=>v.current() && v.img.getClientRects().length);
    const distance=v=>Math.abs(v.img.getBoundingClientRect().top+v.img.clientHeight/2-innerHeight/2);
    const priority=v=>['real','previous','reference'].includes(v.current().side)?1:0;
    const options=visible.sort((a,b)=>priority(a)-priority(b)||distance(a)-distance(b)).map(v=>v.current());
    if (options.length) edit(record(options[0],[0,0,1,1],'','whole'),-1,options);
  };
  el('open').onclick=review;
  el('close').onclick=()=>dialog.close();
  refresh();
  document.documentElement.classList.toggle('ctf-marking',marking);
  function attach() {
    document.querySelectorAll('img[data-ctf]').forEach(img=>bind(img));
    refresh();
  }
  if (document.readyState==='loading') document.addEventListener('DOMContentLoaded',attach);
  else attach();
  if (auto) load();
  return {bind,refresh};
})();
