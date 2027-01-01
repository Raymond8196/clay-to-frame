// SPDX-License-Identifier: GPL-3.0-or-later
'use strict';

const $ = (selector) => document.querySelector(selector);
const modal = $('dialog'),
  fig = $('figure');
const english = document.documentElement.lang === 'en';
const tr = (pair) => pair[Number(english)];
const L = (zh, en) => tr([zh, en]);
const github = 'https://github.com/Raymond8196/clay-to-frame/';
const local = location.protocol === 'file:';
const repo = local ? '../../../' : github + 'blob/main/';
if (local) $('#notes').href = L('README.zh-CN.md', 'README.md');
const { plots, files, stages } = city;
let index = 0,
  step = stages.length - 1,
  tip = 'scenes/rf.py',
  timer;
const items = [
  {
    id: 'city',
    title: ['代码城', 'City of Code'],
    hint: ['53 次提交，53 栋楼', '53 commits, 53 buildings'],
    note: [
      '这座城取自仓库的 8fc8877 版本。每栋楼代表一个 Python 文件。沿前排的轻轨找到主站，再抬头看 rf.py 的屋顶，那里摆着上一次展出的相机。',
      'Each building is one Python file at revision 8fc8877. Follow the train to Main Station, then look up. A miniature RF-35 sits on the roof of rf.py.',
    ],
    pins: [
      [57.5, 43.5],
      [50, 71],
    ],
    views: [
      ['屋顶相机', 'Rooftop camera'],
      ['轻轨站', 'Station'],
    ],
    captions: [
      [
        '相机的机身、镜头和拨盘沿用了项目里的 RF-35 建模代码。楼下的文件名就是它的地址。',
        'The camera body, lens and dials reuse the RF-35 modeling code. Its address is the file name on the sign.',
      ],
      [
        '四节小列车停在芯片正面的 MAIN 站。身后的楼对应运行脚本、工具和测试。',
        'A four-car train at Main Station. The buildings behind it represent the runner, utilities and tests.',
      ],
    ],
    specials: [
      ['history', '提交回放', 'History'],
      ['map', '楼宇索引', 'File map'],
    ],
  },
  {
    id: 'memory',
    title: ['1999 年的最后一分钟', 'The Last Minute of 1999'],
    hint: ['电脑还卡在 99%', 'Still stuck at 99%'],
    note: [
      '窗外已经放起烟花。屏幕显示 23:59，安装进度停在 99%。桌角那张软盘上，藏着这台电脑的主人最怕丢掉的东西。',
      'Fireworks outside. The clock reads 23:59, the installer reads 99%. The disk on the desk holds the one thing its owner would hate to lose.',
    ],
    pins: [
      [18, 77],
      [43, 44],
    ],
    views: [
      ['软盘', 'Floppy disk'],
      ['显像管', 'CRT'],
    ],
    captions: [
      [
        '标签上写着「MY FIRST GAME / DO NOT ERASE!」。那枚小火箭也画在桌子另一端的游戏草稿里。',
        '“MY FIRST GAME / DO NOT ERASE!” The little rocket on the label appears again in the game sketch across the desk.',
      ],
      [
        '像素画面贴合弧形屏幕。桌面和窗外烟花由脚本绘制，随工程保存。',
        'The pixel art follows the curved screen. The generated desktop and fireworks backdrop are packed in the project.',
      ],
    ],
    specials: [],
  },
  {
    id: 'whale',
    title: ['灯城夜邮', 'Night Mail on a Whale'],
    hint: ['月夜、晨光与一只黑猫', 'Moonlight, dawn and a cat'],
    note: [
      '钟楼下方，有一扇亮着灯的小窗。靠近一点，能看见守夜的黑猫和还没寄出的信。',
      'Beneath the clock tower is a little glowing window. Look closer for the black cat guarding the mail.',
    ],
    pins: [
      [43, 44],
      [43, 30],
    ],
    views: [
      ['夜邮局', 'Post office'],
      ['钟楼', 'Clock tower'],
    ],
    captions: [
      [
        '红邮筒、包裹和守在门外的黑猫，与远景里的鲸城在同一座三维场景中。',
        'The postbox, packages and cat all belong to the city in the wide shot.',
      ],
      [
        '近看钟面与屋脊。换到晨光时，表针也随时间转动。',
        'Look closely at the hands and rooflines. The clock shows a different time in the morning.',
      ],
    ],
    specials: [
      ['dawn', '晨光', 'Dawn'],
      ['pair', '昼夜对照', 'Day / night'],
    ],
  },
  {
    id: 'liner',
    title: ['泰坦尼克号剖面', 'Inside Titanic'],
    hint: ['移开右舷，走进船舱', 'Slide the hull open'],
    note: [
      '拉开右舷盖板，从双层门厅的大钟一路看到下层锅炉。船身和房间按展柜微缩模型设计，布局经过艺术化处理。',
      'Slide the hull aside to reveal the grand staircase and the boilers below. This display model uses an illustrative layout.',
    ],
    pins: [
      [48, 55],
      [69, 34],
    ],
    views: [
      ['舱内', 'Interior'],
      ['甲板', 'Deck'],
    ],
    captions: [
      [
        '从楼梯大钟看到餐室、客舱和机舱的仪表。',
        'Look for the clock above the staircase, the dining room, cabins and engine-room gauges.',
      ],
      ['换个角度，看救生艇、烟囱和甲板上的索具。', 'A higher view of the lifeboats, funnels and rigging.'],
    ],
    specials: [
      ['closed', '合上船体', 'Hull'],
      ['pair', '滑动开合', 'Cutaway'],
    ],
  },
];
const repairs = {
  city: [
    'roof-08',
    'roof-09',
    '08 → 09 · RUN',
    '两条屋顶规则同时命中。去掉占用停机坪的机房后，H 和圆环露了出来。',
    'Two rules claimed the same roof. Reserving the pad cleared the H and its ring.',
  ],
  memory: [
    'study',
    'detail',
    '02 → 11',
    '第 02 轮滑盖像是沾了油污。细拉丝让反光变得连贯，旁边也多了一支写过标签的笔。这两张的构图有调整。',
    'The shutter looked greasy in pass 02. Fine brushing restored a continuous highlight. The later shot also reframes the disk and adds the marker.',
  ],
  whale: [
    'ribs-08',
    'ribs-12',
    '08 → 12',
    '34 扇舷窗中有 8 扇离铜箍太近。按每段净宽排窗后，右侧压住竖缝的亮窗移开了。',
    'Eight of 34 windows crowded the ribs. Spacing each bay separately moved the lit window off the band at right.',
  ],
  liner: [
    'study',
    'detail',
    L('04 → 补拍', '04 → Reshoot'),
    '第 04 轮分针压到 II，炉身底部出画。缩短指针、移开廊柱、拉远后重新拍摄。',
    'The minute hand touched II and the frame cut off the boilers. The reshoot uses shorter hands, a moved column and a wider view.',
  ],
};

function node(tag, cls, label) {
  const el = document.createElement(tag);
  if (cls) el.className = cls;
  if (label !== undefined) el.textContent = label;
  return el;
}
function btn(parent, label, fn, cls) {
  const b = node('button', cls, label);
  parent.append(b);
  b.onclick = fn;
  return b;
}
function link(label, url) {
  const a = node('a', '', label);
  a.href = url;
  a.target = '_blank';
  a.rel = 'noopener';
  $('.links').append(a);
  return a;
}
function stop() {
  clearInterval(timer);
  timer = undefined;
}

function compare(left, labels) {
  const mask = new Image();
  mask.className = 'over';
  mask.src = left;
  mask.alt = labels[0];
  const range = node('input', 'split');
  range.type = 'range';
  range.value = 50;
  range.setAttribute('aria-label', labels.join(' / '));
  range.oninput = () => {
    fig.style.setProperty('--split', range.value + '%');
    range.setAttribute(
      'aria-valuetext',
      labels[0] + ' ' + range.value + '%, ' + labels[1] + ' ' + (100 - range.value) + '%',
    );
  };
  range.oninput();
  fig.append(mask, range, node('span', 'divider'));
  for (const [value, label] of [
    [100, labels[0]],
    [50, '50 / 50'],
    [0, labels[1]],
  ]) {
    btn($('.tools'), label, () => {
      range.value = value;
      range.oninput();
    });
  }
}

function timeline(img, full) {
  $('aside p').textContent = L(
    '回放至 8fc8877。排除 docs/，Python 文件每 23 行一层，含空行和注释，至少一层。53 次提交共用 38 种楼层配置。',
    'Through 8fc8877, each Python file outside docs/ gets one floor per 23 lines including blanks and comments, with a one-floor minimum. The 53 commits share 38 floor layouts.',
  );
  const last = stages.length - 1;
  const player = btn($('.tools'), '', () => {
    if (timer) {
      stop();
      display(step);
      return;
    }
    if (step === last) step = 0;
    timer = setInterval(() => {
      if (step + 1 === last) stop();
      display(step + 1);
    }, 500);
    display(step);
  });
  const range = node('input');
  range.type = 'range';
  range.min = 0;
  range.max = last;
  range.setAttribute('aria-label', L('选择提交', 'Select commit'));
  const read = node('div', 'read');
  $('.tools').append(range, read);
  const commit = link(L('此提交 ↗', 'Commit ↗'), github);
  function display(k) {
    step = k;
    range.value = k;
    const r = stages[k];
    img.src = 'city/history/' + r.image + '.jpg';
    full.href = img.src;
    commit.href = github + 'commit/' + r.commit;
    player.textContent = timer ? L('暂停', 'Pause') : L('播放', 'Play');
    const count = L(
      r.count + ' 栋楼　' + r.total.toLocaleString('en-US') + ' 行',
      r.count + ' buildings · ' + r.total.toLocaleString('en-US') + ' lines',
    );
    img.alt = r.commit + ' · ' + count;
    range.setAttribute('aria-valuetext', k + 1 + ' / ' + stages.length + ' · ' + img.alt);
    read.replaceChildren(
      node('b', '', count),
      node('code', '', k + 1 + ' / ' + stages.length + '　' + r.commit),
    );
    if (r.commit === '892192d')
      read.append(
        node(
          'div',
          '',
          L(
            '这次跳高来自 Ruff 格式化，仍然只有 21 个文件。',
            'Ruff reformatted the code. The file count stayed at 21.',
          ),
        ),
      );
  }
  range.oninput = () => {
    stop();
    display(+range.value);
  };
  display(step);
}

function fileMap() {
  $('aside p').textContent = L(
    '点楼或从下方选择文件。地块取自 Blender 工程，行数和源码对应 8fc8877。',
    'Choose a building or file. The lots use Blender coordinates. Line counts and source refer to 8fc8877.',
  );
  const list = node('select');
  list.setAttribute('aria-label', L('选择文件', 'Select a file'));
  const read = node('div', 'read');
  $('.tools').append(list, read);
  const source = link(L('当时的源码 ↗', 'Source at this commit ↗'), github);
  function pick(p) {
    tip = p;
    list.value = p;
    const lines = files[p],
      count = Math.max(1, Math.ceil(lines / 23));
    read.replaceChildren(
      node(
        'b',
        '',
        L(
          lines + ' 行　' + count + ' 层',
          lines + ' lines · ' + count + (count === 1 ? ' floor' : ' floors'),
        ),
      ),
      node('code', '', p),
    );
    fig.querySelectorAll('.lot').forEach((b) => b.setAttribute('aria-pressed', b.title === p));
    source.href = github + 'blob/' + stages.at(-1).commit + '/' + p;
  }
  // The orthographic frame spans 238 x 188 mm. Each button covers one 19 mm lot.
  Object.keys(plots)
    .sort()
    .forEach((p) => {
      const [x, y] = plots[p];
      list.append(new Option(p, p));
      const b = btn(fig, '', () => pick(p), 'lot');
      b.title = p;
      b.setAttribute('aria-label', p);
      Object.assign(b.style, {
        width: (19 / 238) * 100 + '%',
        height: (19 / 188) * 100 + '%',
        left: 50 + (x / 238) * 100 + '%',
        top: 50 - (y / 188) * 100 + '%',
      });
    });
  list.onchange = () => pick(list.value);
  pick(tip);
}

function openStudy(i, mode = 'hero') {
  index = (i + items.length) % items.length;
  const item = items[index];
  const states = [
    ['hero', '全景', 'Overview'],
    ['detail', ...item.views[0]],
    ['extra', ...item.views[1]],
    ...item.specials,
    ['repair', '返修局部', 'Repair'],
    ['before', '初稿对照', 'Before / after'],
  ];
  if (!modal.open) modal.showModal();
  $('#subject').textContent = tr(item.title);
  $('#number').textContent = '0' + (index + 1) + ' / 04';
  const strip = $('.strip');
  strip.replaceChildren();
  for (const [key, zh, en] of states) {
    const b = btn(strip, L(zh, en), () => show(key));
    b.dataset.key = key;
  }
  function show(key) {
    stop();
    const at = states.findIndex((s) => s[0] === key);
    if (at < 0) return show('hero');
    const base = item.id + '/';
    const title = tr(states[at].slice(1));
    const hash = '#' + item.id + (key === 'hero' ? '' : '/' + key);
    history.replaceState(null, '', hash);
    strip.querySelectorAll('button').forEach((b) => {
      b.classList.toggle('active', b.dataset.key === key);
      b.setAttribute('aria-pressed', b.dataset.key === key);
    });
    const img = new Image();
    img.alt = tr(item.title) + ' · ' + title;
    fig.className = '';
    fig.replaceChildren(img);
    $('.tools').replaceChildren();
    $('.links').replaceChildren();
    const full = link(L('打开大图 ↗', 'Full image ↗'), base + 'hero.jpg');
    link(L('场景脚本 ↗', 'Scene script ↗'), repo + 'scenes/' + item.id + '.py');
    link(L('复盘与命令 ↗', 'Notes and commands ↗'), $('#notes').href + '#' + item.id);
    const swap = link($('#language').textContent, $('#language').href + hash);
    swap.removeAttribute('target');
    $('.info').textContent = '0' + (at + 1) + ' / 0' + states.length + '   ·   ' + item.id.toUpperCase();
    $('aside h3').textContent = at ? title : tr(item.hint);
    $('aside p').textContent = tr(at > 0 && at < 3 ? item.captions[at - 1] : item.note);
    const path = ['detail', 'extra', 'closed', 'dawn', 'map'].includes(key) ? key : 'hero';
    if (key === 'history') {
      timeline(img, full);
      return;
    }
    if (key === 'repair') {
      const [before, after, caption, zh, en] = repairs[item.id];
      img.src = base + after + '.jpg';
      full.href = img.src;
      $('aside h3').textContent = caption;
      $('aside p').textContent = L(zh, en);
      if (item.id === 'city') fig.className = 'roof';
      if (item.id === 'whale') fig.className = 'ribs';
      compare(base + before + '.jpg', [L('返修前', 'Before'), L('返修后', 'After')]);
      return;
    }
    img.src = base + path + '.jpg';
    full.href = img.src;
    if (key === 'hero')
      item.pins.forEach(([x, y], i) => {
        const tag = tr(item.views[i]);
        const pin = btn(
          fig,
          '+',
          () => {
            const b = strip.children[i + 1];
            b.click();
            b.focus();
          },
          'pin',
        );
        pin.setAttribute('aria-label', tag);
        pin.append(node('span', '', tag));
        pin.style.left = x + '%';
        pin.style.top = y + '%';
      });
    if (key === 'before') {
      $('aside p').textContent = L(
        '拖动分界线。左侧是试拍，右侧是精修。部分镜头的构图也有调整。',
        'Drag to compare the early study on the left with the refined render on the right. Some framing has changed.',
      );
      compare('before/' + item.id + '.jpg', [L('试拍', 'Before'), L('精修', 'After')]);
    }
    if (key === 'pair') {
      const whale = item.id === 'whale';
      $('aside p').textContent = whale
        ? L(
            '同一脚本分两次建场，主机位一致。沿钟楼拖动，看表针从 02:20 转到 10:08，窗灯熄灭。天幕按这一机位设计。',
            'Two builds from one script share a camera angle. Drag across the clock tower to see 02:20 become 10:08. The sky is staged for this view.',
          )
        : L(
            '同一份工程、同一台相机。拖动分界线，比较合上的船体和隐藏右舷盖板后的内部。',
            'One project, one camera. Drag to compare the hull with the same shot after hiding the starboard panel.',
          );
      compare(
        base + (whale ? 'dawn' : 'closed') + '.jpg',
        whale ? [L('晨光', 'Dawn'), L('夜航', 'Night')] : [L('合上', 'Closed'), L('打开', 'Open')],
      );
    }
    if (key === 'map') fileMap();
  }
  show(mode);
  modal.scrollTop = 0;
}
document.querySelectorAll('.tile').forEach((a, i) => {
  a.onclick = (e) => {
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    openStudy(i);
  };
});
$('#prev').onclick = () => openStudy(index - 1);
$('#next').onclick = () => openStudy(index + 1);
$('#exit').onclick = () => modal.close();
modal.addEventListener('close', () => {
  stop();
  if (!modal.open && location.hash) history.replaceState(null, '', location.href.split('#')[0]);
});
modal.addEventListener('keydown', (e) => {
  if (!['INPUT', 'SELECT'].includes(e.target.tagName) && ['ArrowLeft', 'ArrowRight'].includes(e.key)) {
    e.preventDefault();
    openStudy(index + (e.key === 'ArrowLeft' ? -1 : 1));
  }
});
function readHash() {
  const [id, mode] = location.hash.slice(1).split('/');
  const n = items.findIndex((item) => item.id === id);
  if (n >= 0) openStudy(n, mode);
  else if (modal.open) modal.close();
}
window.addEventListener('hashchange', readHash);
readHash();
