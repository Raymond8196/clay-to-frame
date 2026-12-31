const studies = {
  "alpine": {
    "baseline": 21,
    "frames": [
      {
        "n": 1,
        "backend": "CPU",
        "file": "01_look_hero.png",
        "stage": "look",
        "w": 640,
        "h": 360,
        "spp": 8,
        "seconds": 6,
        "title": [
          "First terrain",
          "山体初稿"
        ],
        "notes": [
          "The first terrain has gaps at its base, a flat orange sky and little depth.",
          "第一版山脚出现断层，天空偏橙，前后山体难以分辨。"
        ],
        "source": "alpine/01_look_hero.py",
        "img": "alpine/01_look_hero.jpg",
        "lint": [
          [
            "flat-material",
            "gneiss",
            "constant Roughness"
          ],
          [
            "camera",
            "cam",
            "no depth of field"
          ]
        ]
      },
      {
        "n": 2,
        "backend": "CPU",
        "file": "02_look_hero.png",
        "stage": "look",
        "w": 640,
        "h": 360,
        "spp": 8,
        "seconds": 6,
        "title": [
          "Close the gaps",
          "修补山脚"
        ],
        "notes": [
          "Close the terrain edges, separate the ridges and increase the contrast of the snow.",
          "封住地形边界，分开远近山脊，抬高雪线明暗对比。"
        ],
        "source": "alpine/02_look_hero.py",
        "img": "alpine/02_look_hero.jpg",
        "lint": []
      },
      {
        "n": 3,
        "backend": "CPU",
        "file": "03_final_hero.png",
        "stage": "final",
        "w": 960,
        "h": 540,
        "spp": 12,
        "seconds": 12,
        "title": [
          "Extend the slopes",
          "延展坡面"
        ],
        "notes": [
          "Extend slopes towards the camera to remove vertical cuts at the base.",
          "延长朝向相机的坡面，消除山脚竖直的切口。"
        ],
        "source": "alpine/03_final_hero.py",
        "img": "alpine/03_final_hero.jpg",
        "lint": []
      },
      {
        "n": 4,
        "backend": "CPU",
        "file": "04_final_hero.png",
        "stage": "final",
        "w": 1600,
        "h": 900,
        "spp": 40,
        "seconds": 85,
        "title": [
          "First gallery frame",
          "首版成片"
        ],
        "notes": [
          "Add fine displacement and side light. This was the first gallery image.",
          "加入细碎地形和侧光，保留首版作品集使用的画面。"
        ],
        "source": "alpine/04_final_hero.py",
        "img": "alpine/04_final_hero.jpg",
        "lint": []
      },
      {
        "n": 5,
        "backend": "CPU",
        "file": "05_look_hero.png",
        "stage": "look",
        "w": 832,
        "h": 468,
        "spp": 10,
        "seconds": 6,
        "title": [
          "New ridgelines",
          "重建山脊"
        ],
        "notes": [
          "Intersect asymmetric rock faces and carve downhill grooves. Use grade, altitude and hollows to place snow.",
          "用不对称岩面搭起群峰，沿坡向刻沟。雪量由坡度、海拔和积雪洼地控制。"
        ],
        "source": "alpine/05_look_hero.py",
        "img": "alpine/05_look_hero.jpg",
        "lint": []
      },
      {
        "n": 6,
        "backend": "CPU",
        "file": "06_look_hero.png",
        "stage": "look",
        "w": 896,
        "h": 504,
        "spp": 12,
        "seconds": 6,
        "title": [
          "Snow cover",
          "加厚积雪"
        ],
        "notes": [
          "Too much rock was showing. Fill the gullies, twist the main ridge and bring light across its face.",
          "第 5 轮岩面占比过高。扩大雪面，扭转主脊，旋转日出侧光，山顶开始有受光面。"
        ],
        "source": "alpine/06_look_hero.py",
        "img": "alpine/06_look_hero.jpg",
        "lint": []
      },
      {
        "n": 7,
        "backend": "CPU",
        "file": "07_look_hero.png",
        "stage": "look",
        "w": 960,
        "h": 540,
        "spp": 18,
        "seconds": 9,
        "title": [
          "Mist test",
          "山腰云带"
        ],
        "notes": [
          "Block low sunlight with an off-camera ridge and try five layers of procedural mist. They obscure too much of the mountain.",
          "用画外山体遮住低处的阳光，试加五层程序雾。雾过于均匀，遮住了山腰。"
        ],
        "source": "alpine/07_look_hero.py",
        "img": "alpine/07_look_hero.jpg",
        "lint": []
      },
      {
        "n": 8,
        "backend": "CPU",
        "file": "08_look_hero.png",
        "stage": "look",
        "w": 1024,
        "h": 576,
        "spp": 18,
        "seconds": 12,
        "title": [
          "Reveal the middle distance",
          "打开中景"
        ],
        "notes": [
          "Lower and thin the mist, increase rock detail and test a cooler sky.",
          "压低云带，减弱不透明度，增加岩壁细节，试冷色天空。"
        ],
        "source": "alpine/08_look_hero.py",
        "img": "alpine/08_look_hero.jpg",
        "lint": []
      },
      {
        "n": 9,
        "backend": "CPU",
        "file": "09_look_hero.png",
        "stage": "look",
        "w": 1152,
        "h": 648,
        "spp": 24,
        "seconds": 19,
        "title": [
          "Fractured rock",
          "风蚀与碎岩"
        ],
        "notes": [
          "Break up the snow line with surface normals, wind patterns and fissures. Frame the summit with a dark foreground spur.",
          "将局部法线、风蚀纹理和岩层裂隙纳入积雪分布，用前景暗山衬托主峰。"
        ],
        "source": "alpine/09_look_hero.py",
        "img": "alpine/09_look_hero.jpg",
        "lint": []
      },
      {
        "n": 10,
        "backend": "CPU",
        "file": "10_look_hero.png",
        "stage": "look",
        "w": 1280,
        "h": 720,
        "spp": 24,
        "seconds": 25,
        "title": [
          "Tighter framing",
          "调整取景"
        ],
        "notes": [
          "Refine the mesh, add high clouds and change the lens from 39 mm to 41 mm.",
          "提高网格密度，增加高层云，把焦距从 39 毫米调到 41 毫米。"
        ],
        "source": "alpine/10_look_hero.py",
        "img": "alpine/10_look_hero.jpg",
        "lint": []
      },
      {
        "n": 11,
        "backend": "CPU",
        "file": "11_look_hero.png",
        "stage": "look",
        "w": 1120,
        "h": 630,
        "spp": 16,
        "seconds": 26,
        "title": [
          "Cooler background",
          "冷暖分层"
        ],
        "notes": [
          "Reduce granular snow and add more haze to distant ridges. A dark band appears above the peak.",
          "减少雪面碎点，给远山增加空气透视。天顶出现一条太整齐的深色带。"
        ],
        "source": "alpine/11_look_hero.py",
        "img": "alpine/11_look_hero.jpg",
        "lint": []
      },
      {
        "n": 12,
        "backend": "CPU",
        "file": "12_look_hero.png",
        "stage": "look",
        "w": 1152,
        "h": 648,
        "spp": 16,
        "seconds": 36,
        "title": [
          "Cloud edges",
          "调整云缘"
        ],
        "notes": [
          "Soften the band and warm the gaps in the cloud. Check the contrast between the summit and valley.",
          "弱化深色带，让云隙透出暖光，比较峰顶受光面和谷底的明暗差。"
        ],
        "source": "alpine/12_look_hero.py",
        "img": "alpine/12_look_hero.jpg",
        "lint": []
      },
      {
        "n": 13,
        "backend": "CPU",
        "file": "13_final_hero.png",
        "stage": "final",
        "w": 2560,
        "h": 1440,
        "spp": 64,
        "seconds": 275,
        "title": [
          "First revision",
          "第一次精修"
        ],
        "notes": [
          "Retain the 41 mm view, terrain and sky of round 12 for a 2560 × 1440 render with a 64-sample limit.",
          "沿用第 12 轮的 41 毫米视角、山体和天光，按 2560 × 1440、64 采样上限渲染。"
        ],
        "source": "alpine/13_final_hero.py",
        "img": "alpine/13_final_hero.jpg",
        "lint": []
      },
      {
        "n": 14,
        "backend": "OptiX",
        "file": "14_look_hero.png",
        "stage": "look",
        "w": 1152,
        "h": 648,
        "spp": 24,
        "seconds": 8,
        "title": [
          "Exposed rock",
          "裸岩检查"
        ],
        "notes": [
          "Remove the mist sheets and cut inclined beds and cross-joints into the terrain. The dark face looks striped and the summit loses too much snow.",
          "撤下雾片，在地形上切出倾斜层理和交错裂缝。暗壁层纹太齐，峰顶留雪不足。"
        ],
        "source": "alpine/14_look_hero.py",
        "img": "alpine/14_look_hero.jpg",
        "lint": []
      },
      {
        "n": 15,
        "backend": "OptiX",
        "file": "15_look_hero.png",
        "stage": "look",
        "w": 1152,
        "h": 648,
        "spp": 24,
        "seconds": 11,
        "title": [
          "Valley cloud",
          "谷地积云"
        ],
        "notes": [
          "Restore snow in the gullies and scatter light through a 3D cloud. The bank hides the foothills and the western shadow cuts a straight line through it.",
          "给沟槽补雪，改用三维体积散射。云体太厚，西侧遮光物在云上留下笔直的分界。"
        ],
        "source": "alpine/15_look_hero.py",
        "img": "alpine/15_look_hero.jpg",
        "lint": [
          [
            "sharp-edge",
            "inversion",
            "6.7x its own size in unbevelled edges"
          ]
        ]
      },
      {
        "n": 16,
        "backend": "OptiX",
        "file": "16_look_hero.png",
        "stage": "look",
        "w": 1280,
        "h": 720,
        "spp": 32,
        "seconds": 12,
        "title": [
          "Breaks in the bank",
          "云隙与山口"
        ],
        "notes": [
          "Open gaps above a lower current of fog. An uneven ridge outside the frame lets sunlight through its saddles.",
          "降低云的覆盖率，在下方加入冷雾，让阳光穿过画面外起伏的山口。"
        ],
        "source": "alpine/16_look_hero.py",
        "img": "alpine/16_look_hero.jpg",
        "lint": []
      },
      {
        "n": 17,
        "backend": "OptiX",
        "file": "17_look_hero.png",
        "stage": "look",
        "w": 1280,
        "h": 720,
        "spp": 40,
        "seconds": 24,
        "title": [
          "Branching gullies",
          "侵蚀支沟"
        ],
        "notes": [
          "Subdivide the main range and cut finer gullies. Smaller ray-marching steps resolve the cloud tops, though the bank still looks level.",
          "细分主峰地形，沿山体刻出次级沟槽。缩短体积步长后云顶更清楚，云带仍过平。"
        ],
        "source": "alpine/17_look_hero.py",
        "img": "alpine/17_look_hero.jpg",
        "lint": []
      },
      {
        "n": 18,
        "backend": "OptiX",
        "file": "18_look_hero.png",
        "stage": "look",
        "w": 1440,
        "h": 810,
        "spp": 48,
        "seconds": 33,
        "title": [
          "Summit wind",
          "峰顶风雪"
        ],
        "notes": [
          "Anchor airborne ice to the highest mesh vertex and vary cloud height across the valley. The spindrift is barely visible against the bright sky.",
          "从地形最高点生成顺风的冰晶体积，错开云底高度。吹雪在亮天前几乎看不见。"
        ],
        "source": "alpine/18_look_hero.py",
        "img": "alpine/18_look_hero.jpg",
        "lint": []
      },
      {
        "n": 19,
        "backend": "OptiX",
        "file": "19_look_hero.png",
        "stage": "look",
        "w": 1600,
        "h": 900,
        "spp": 48,
        "seconds": 46,
        "title": [
          "Cool sky and rime",
          "冷天光与碎冰"
        ],
        "notes": [
          "Catch light on small ledges, shear the cloud edges and cool the upper sky. The plume is too solid and ends abruptly.",
          "提亮暗壁小岩架上的碎冰，加入风切云丝，压冷天顶。吹雪过浓，右端出现截断感。"
        ],
        "source": "alpine/19_look_hero.py",
        "img": "alpine/19_look_hero.jpg",
        "lint": []
      },
      {
        "n": 20,
        "backend": "OptiX",
        "file": "20_look_hero.png",
        "stage": "look",
        "w": 1408,
        "h": 792,
        "spp": 40,
        "seconds": 49,
        "title": [
          "Fading spindrift",
          "吹雪消散"
        ],
        "notes": [
          "Fade the plume along the lee slope. Erode the edges of the three-dimensional cloud field and retain mist near the valley floor.",
          "让吹雪沿背风坡逐渐消散，增加三维云团边缘的孔隙和起伏，保留山脚的冷雾。"
        ],
        "source": "alpine/20_look_hero.py",
        "img": "alpine/20_look_hero.jpg",
        "lint": []
      },
      {
        "n": 21,
        "backend": "OptiX",
        "file": "21_final_hero.png",
        "stage": "final",
        "w": 2560,
        "h": 1440,
        "spp": 64,
        "seconds": 133,
        "title": [
          "Previous gallery frame",
          "上版成片"
        ],
        "notes": [
          "Increase the main terrain grid to 3280 × 1712 and lift the spindrift slightly. Inspect the cliffs, snow and cloud gaps with a 64-sample limit.",
          "主峰网格增至 3280 × 1712，略提高吹雪的可见度。以 64 采样为上限检查岩壁、积雪和云隙。"
        ],
        "source": "alpine/21_final_hero.py",
        "img": "alpine/21_final_hero.jpg",
        "lint": []
      },
      {
        "n": 22,
        "backend": "OptiX",
        "file": "22_look_hero.png",
        "stage": "look",
        "w": 1408,
        "h": 792,
        "spp": 24,
        "seconds": 26,
        "title": [
          "Offset fractures",
          "错动断裂"
        ],
        "notes": [
          "Remove repeating steps in the terrain and bands in the shader. Two intersecting fracture systems cut the cliff. Keep the clouds from round 21.",
          "移去网格和材质中重复的等距层纹，用两组不连续裂隙分割岩面。保留第 21 轮的云雾，观察暗壁变化。"
        ],
        "source": "alpine/22_look_hero.py",
        "img": "alpine/22_look_hero.jpg",
        "lint": []
      },
      {
        "n": 23,
        "backend": "OptiX",
        "file": "23_look_hero.png",
        "stage": "look",
        "w": 1440,
        "h": 810,
        "spp": 28,
        "seconds": 29,
        "title": [
          "Runoff channels",
          "汇流冲沟"
        ],
        "notes": [
          "Route meltwater down steep slopes and cut channels at confluences. Too much snow collects in the gullies, leaving long white streaks.",
          "按坡面高差分配融水，刻出汇流冲沟。沟中留雪过多，在暗壁上形成过长的白线。"
        ],
        "source": "alpine/23_look_hero.py",
        "img": "alpine/23_look_hero.jpg",
        "lint": []
      },
      {
        "n": 24,
        "backend": "OptiX",
        "file": "24_look_hero.png",
        "stage": "look",
        "w": 1440,
        "h": 810,
        "spp": 28,
        "seconds": 33,
        "title": [
          "Terrain lift",
          "依地形抬升"
        ],
        "notes": [
          "Reduce channel depth. Sample elevations from the mesh to lift fog along windward slopes. A thick grey band still covers the right side.",
          "减浅雪沟，用地形网格生成高度图，让雾在迎风坡抬升。右侧云层连成了一条厚灰带。"
        ],
        "source": "alpine/24_look_hero.py",
        "img": "alpine/24_look_hero.jpg",
        "lint": []
      },
      {
        "n": 25,
        "backend": "OptiX",
        "file": "25_look_hero.png",
        "stage": "look",
        "w": 1440,
        "h": 810,
        "spp": 32,
        "seconds": 46,
        "title": [
          "Breaking up the bank",
          "云缘与云隙"
        ],
        "notes": [
          "Vary the altitude of each current and curl the edges of the bank. Warm mist obscures parts of the cliff.",
          "让不同高度的气流卷起云缘，在云团之间留出空隙。山腰暖雾遮住部分岩壁。"
        ],
        "source": "alpine/25_look_hero.py",
        "img": "alpine/25_look_hero.jpg",
        "lint": []
      },
      {
        "n": 26,
        "backend": "OptiX",
        "file": "26_look_hero.png",
        "stage": "look",
        "w": 1600,
        "h": 900,
        "spp": 32,
        "seconds": 47,
        "title": [
          "Oblique ledges",
          "侧向岩架"
        ],
        "notes": [
          "Interrupt the long face with tapering ledges, vary mineral colour and thin the wisps at the slope. A few ledges on the left stand out too far.",
          "用逐渐变薄的斜向岩架截断长岩壁，增加矿物色差，减淡贴坡雾。左侧几处岩架落差过大。"
        ],
        "source": "alpine/26_look_hero.py",
        "img": "alpine/26_look_hero.jpg",
        "lint": []
      },
      {
        "n": 27,
        "backend": "OptiX",
        "file": "27_final_hero.png",
        "stage": "final",
        "w": 2560,
        "h": 1440,
        "spp": 64,
        "seconds": 168,
        "title": [
          "Daybreak final",
          "破晓成片"
        ],
        "notes": [
          "Reduce the height of the ledges and refine the distant range. A 3392 × 1760 grid defines the main massif. Fine mist rises over cooler valley clouds.",
          "收小岩架落差，增加远山细分。主峰使用 3392 × 1760 网格，保留从迎风坡抬升的薄雾和下方冷云。"
        ],
        "source": "alpine/27_final_hero.py",
        "img": "../alpine.jpg",
        "lint": []
      }
    ]
  },
  "courtyard": {
    "baseline": 15,
    "frames": [
      {
        "n": 1,
        "backend": "CPU",
        "file": "01_look_hero.png",
        "stage": "look",
        "w": 640,
        "h": 360,
        "spp": 8,
        "seconds": 1,
        "title": [
          "Courtyard blockout",
          "初始布局"
        ],
        "notes": [
          "Block out the pool, stairs and terracotta arches. The leaves have no material yet.",
          "以赤陶色拱墙、楼梯和水池确定比例。龙舌兰缺少叶片材质。"
        ],
        "source": "courtyard/01_look_hero.py",
        "img": "courtyard/01_look_hero.jpg",
        "lint": [
          [
            "sharp-edge",
            "urn",
            "4.7x its own size in unbevelled edges"
          ],
          [
            "no-material",
            "agave",
            "no material at all"
          ],
          [
            "flat-material",
            "terracotta",
            "constant Roughness"
          ],
          [
            "flat-material",
            "chalk",
            "constant Roughness"
          ],
          [
            "flat-material",
            "stone",
            "constant Roughness"
          ],
          [
            "flat-material",
            "wind",
            "constant Roughness"
          ],
          [
            "flat-material",
            "earth",
            "constant Roughness"
          ]
        ]
      },
      {
        "n": 2,
        "backend": "CPU",
        "file": "02_look_hero.png",
        "stage": "look",
        "w": 640,
        "h": 360,
        "spp": 8,
        "seconds": 1,
        "title": [
          "Leaf colour",
          "叶片着色"
        ],
        "notes": [
          "Assign the agave material and check clearance around the pots.",
          "补上叶片材质，检查花盆和楼梯间距。"
        ],
        "source": "courtyard/02_look_hero.py",
        "img": "courtyard/02_look_hero.jpg",
        "lint": [
          [
            "sharp-edge",
            "urn",
            "4.7x its own size in unbevelled edges"
          ],
          [
            "flat-material",
            "terracotta",
            "constant Roughness"
          ],
          [
            "flat-material",
            "chalk",
            "constant Roughness"
          ],
          [
            "flat-material",
            "stone",
            "constant Roughness"
          ],
          [
            "flat-material",
            "wind",
            "constant Roughness"
          ],
          [
            "flat-material",
            "earth",
            "constant Roughness"
          ]
        ]
      },
      {
        "n": 3,
        "backend": "CPU",
        "file": "03_look_hero.png",
        "stage": "look",
        "w": 640,
        "h": 360,
        "spp": 8,
        "seconds": 4,
        "title": [
          "Stair clearance",
          "修正楼梯"
        ],
        "notes": [
          "Resolve the overlap between the arch and stairs and rebuild the landing.",
          "处理右侧楼梯与拱门重叠的问题，整理楼梯平台。"
        ],
        "source": "courtyard/03_look_hero.py",
        "img": "courtyard/03_look_hero.jpg",
        "lint": [
          [
            "sharp-edge",
            "urn",
            "4.7x its own size in unbevelled edges"
          ],
          [
            "flat-material",
            "terracotta",
            "constant Roughness"
          ],
          [
            "flat-material",
            "chalk",
            "constant Roughness"
          ],
          [
            "flat-material",
            "stone",
            "constant Roughness"
          ],
          [
            "flat-material",
            "wind",
            "constant Roughness"
          ],
          [
            "flat-material",
            "earth",
            "constant Roughness"
          ]
        ]
      },
      {
        "n": 4,
        "backend": "CPU",
        "file": "04_look_hero.png",
        "stage": "look",
        "w": 640,
        "h": 360,
        "spp": 8,
        "seconds": 2,
        "title": [
          "Palm shadows",
          "棕榈投影"
        ],
        "notes": [
          "Use off-camera fronds to break up the sunlight on the plaster and pool.",
          "在画面外搭建棕榈叶，试验墙面和水面的碎影。"
        ],
        "source": "courtyard/04_look_hero.py",
        "img": "courtyard/04_look_hero.jpg",
        "lint": [
          [
            "sharp-edge",
            "urn",
            "4.7x its own size in unbevelled edges"
          ],
          [
            "flat-material",
            "wind",
            "constant Roughness"
          ]
        ]
      },
      {
        "n": 5,
        "backend": "CPU",
        "file": "05_final_hero.png",
        "stage": "final",
        "w": 960,
        "h": 540,
        "spp": 12,
        "seconds": 4,
        "title": [
          "Pots and plaster",
          "陶罐和灰泥"
        ],
        "notes": [
          "Reshape the urns and their rims and adjust the plaster grain.",
          "调整陶罐轮廓、口沿和灰泥颗粒。"
        ],
        "source": "courtyard/05_final_hero.py",
        "img": "courtyard/05_final_hero.jpg",
        "lint": []
      },
      {
        "n": 6,
        "backend": "CPU",
        "file": "06_final_hero.png",
        "stage": "final",
        "w": 1600,
        "h": 900,
        "spp": 40,
        "seconds": 35,
        "title": [
          "Full-size inspection",
          "检查大图"
        ],
        "notes": [
          "The larger render reveals a dark gap beside the stairs.",
          "大图暴露了楼梯根部的黑缝。"
        ],
        "source": "courtyard/06_final_hero.py",
        "img": "courtyard/06_final_hero.jpg",
        "lint": []
      },
      {
        "n": 7,
        "backend": "CPU",
        "file": "07_look_hero.png",
        "stage": "look",
        "w": 832,
        "h": 468,
        "spp": 12,
        "seconds": 3,
        "title": [
          "Coping stones",
          "补齐池沿"
        ],
        "notes": [
          "Close the gap, divide the coping into individual stones and move the palm shadows.",
          "补齐池边压顶，重排石块和接缝，修正树影位置。"
        ],
        "source": "courtyard/07_look_hero.py",
        "img": "courtyard/07_look_hero.jpg",
        "lint": []
      },
      {
        "n": 8,
        "backend": "CPU",
        "file": "08_final_hero.png",
        "stage": "final",
        "w": 1600,
        "h": 900,
        "spp": 40,
        "seconds": 21,
        "title": [
          "First gallery frame",
          "首版成片"
        ],
        "notes": [
          "This was the first gallery image. The space behind the arches still looks empty.",
          "保存首版作品集画面。拱廊后方缺少空间层次。"
        ],
        "source": "courtyard/08_final_hero.py",
        "img": "courtyard/08_final_hero.jpg",
        "lint": []
      },
      {
        "n": 9,
        "backend": "CPU",
        "file": "09_look_hero.png",
        "stage": "look",
        "w": 896,
        "h": 504,
        "spp": 12,
        "seconds": 5,
        "title": [
          "Cedar doors",
          "雪松木门"
        ],
        "notes": [
          "Deepen the arcade. Add cedar doors with studs and knockers, lanterns, beams and stone treads.",
          "加深门廊，加入木门、门钉、叩环、吊灯、檐木和石质踏面。"
        ],
        "source": "courtyard/09_look_hero.py",
        "img": "courtyard/09_look_hero.jpg",
        "lint": [
          [
            "sharp-edge",
            "collar",
            "6.1x its own size in unbevelled edges"
          ],
          [
            "flat-material",
            "seed glass",
            "constant Base Color and Roughness"
          ]
        ]
      },
      {
        "n": 10,
        "backend": "CPU",
        "file": "10_look_hero.png",
        "stage": "look",
        "w": 960,
        "h": 540,
        "spp": 16,
        "seconds": 7,
        "title": [
          "Pool refraction",
          "水面折射"
        ],
        "notes": [
          "Refract a celadon mosaic through a displaced surface. Approximate caustics in the tile shader and add fill to the doors.",
          "改用有起伏的网格折射青瓷马赛克，在砖面材质中模拟焦散，补木门反射光。"
        ],
        "source": "courtyard/10_look_hero.py",
        "img": "courtyard/10_look_hero.jpg",
        "lint": []
      },
      {
        "n": 11,
        "backend": "CPU",
        "file": "11_look_hero.png",
        "stage": "look",
        "w": 1024,
        "h": 576,
        "spp": 16,
        "seconds": 9,
        "title": [
          "Bougainvillea",
          "三角梅试种"
        ],
        "notes": [
          "Test the canopy, translucent bracts and shadows. Some leaves are still detached.",
          "测试花冠、透光苞片和影子。有些叶片没有连到枝条上。"
        ],
        "source": "courtyard/11_look_hero.py",
        "img": "courtyard/11_look_hero.jpg",
        "lint": []
      },
      {
        "n": 12,
        "backend": "CPU",
        "file": "12_look_hero.png",
        "stage": "look",
        "w": 1088,
        "h": 612,
        "spp": 16,
        "seconds": 11,
        "title": [
          "Stems and tiles",
          "枝条与釉砖"
        ],
        "notes": [
          "Connect petioles to branches. Add planting beds, fallen bracts and glazed risers.",
          "将叶柄接回枝条，补种植穴和落花，在楼梯立面嵌入釉砖。"
        ],
        "source": "courtyard/12_look_hero.py",
        "img": "courtyard/12_look_hero.jpg",
        "lint": [
          [
            "sharp-edge",
            "petioles",
            "515.6x its own size in unbevelled edges"
          ]
        ]
      },
      {
        "n": 13,
        "backend": "CPU",
        "file": "13_look_hero.png",
        "stage": "look",
        "w": 1152,
        "h": 648,
        "spp": 20,
        "seconds": 14,
        "title": [
          "Foreground palm",
          "近景棕榈"
        ],
        "notes": [
          "Refine agave margins and petioles, mute the glazed tiles and introduce three palm fronds near the camera.",
          "细化龙舌兰叶缘和叶柄，降低釉砖饱和度，试加三片近景棕榈叶。"
        ],
        "source": "courtyard/13_look_hero.py",
        "img": "courtyard/13_look_hero.jpg",
        "lint": [
          [
            "sharp-edge",
            "date palm.002",
            "3.7x its own size in unbevelled edges"
          ]
        ]
      },
      {
        "n": 14,
        "backend": "CPU",
        "file": "14_look_hero.png",
        "stage": "look",
        "w": 1152,
        "h": 648,
        "spp": 20,
        "seconds": 19,
        "title": [
          "Weathering and sun",
          "水痕和斜阳"
        ],
        "notes": [
          "Keep one foreground frond and ground the vines. Add moisture marks, step lights, pool bounce and paving joints.",
          "保留一片近景棕榈叶，修正树脚接地。给墙脚加潮痕，补阶灯、水面反光和石板缝。"
        ],
        "source": "courtyard/14_look_hero.py",
        "img": "courtyard/14_look_hero.jpg",
        "lint": []
      },
      {
        "n": 15,
        "backend": "CPU",
        "file": "15_final_hero.png",
        "stage": "final",
        "w": 2560,
        "h": 1440,
        "spp": 64,
        "seconds": 250,
        "title": [
          "Previous gallery frame",
          "上版成片"
        ],
        "notes": [
          "Keep the previous view. Fine-tune glaze roughness, sky fill and vignette for the 2560 × 1440 frame with a 64-sample limit.",
          "保留上一轮机位，轻调釉砖粗糙度、环境补光和暗角，按 2560 × 1440、64 采样上限出图。"
        ],
        "source": "courtyard/15_final_hero.py",
        "img": "courtyard/15_final_hero.jpg",
        "lint": []
      },
      {
        "n": 16,
        "backend": "OptiX",
        "file": "16_look_hero.png",
        "stage": "look",
        "w": 1280,
        "h": 720,
        "spp": 24,
        "seconds": 8,
        "title": [
          "Travertine paving",
          "洞石铺装"
        ],
        "notes": [
          "Lay variable-length slabs with pores, mortar and small bevels. Soften the underwater grout. A gap opens at the lower right.",
          "按不同板长重铺地面，加孔隙、灰浆和窄倒角，减弱池底砖缝。右下角露出一条空槽。"
        ],
        "source": "courtyard/16_look_hero.py",
        "img": "courtyard/16_look_hero.jpg",
        "lint": []
      },
      {
        "n": 17,
        "backend": "OptiX",
        "file": "17_look_hero.png",
        "stage": "look",
        "w": 1440,
        "h": 810,
        "spp": 32,
        "seconds": 11,
        "title": [
          "Pots and planting",
          "陶盆与植株"
        ],
        "notes": [
          "Close the poolside gap. Pair a potted olive with two groups of aloe. Model rolled rims and soil, and vary mineral deposits on the clay.",
          "封住池沿空槽。左边种橄榄，右边组合高低不同的芦荟，重做陶盆翻边、土面和盐渍。"
        ],
        "source": "courtyard/17_look_hero.py",
        "img": "courtyard/17_look_hero.jpg",
        "lint": [
          [
            "sharp-edge",
            "earth",
            "6.2x its own size in unbevelled edges"
          ],
          [
            "sharp-edge",
            "branch.002",
            "6.7x its own size in unbevelled edges"
          ],
          [
            "flat-material",
            "two-tone olive foliage",
            "constant Roughness"
          ],
          [
            "flat-material",
            "aloe",
            "constant Roughness"
          ]
        ]
      },
      {
        "n": 18,
        "backend": "OptiX",
        "file": "18_look_hero.png",
        "stage": "look",
        "w": 1280,
        "h": 720,
        "spp": 32,
        "seconds": 10,
        "title": [
          "Foreground branches",
          "前景枝条"
        ],
        "notes": [
          "Replace the palm with olive branches. Vary leaf orientation and near-field focus. The nearest sprays overlap the flowers.",
          "用三维橄榄枝替换棕榈叶，改变叶片朝向和焦外虚化。近景枝条遮住了部分花丛。"
        ],
        "source": "courtyard/18_look_hero.py",
        "img": "courtyard/18_look_hero.jpg",
        "lint": [
          [
            "sharp-edge",
            "branch.413",
            "5.6x its own size in unbevelled edges"
          ]
        ]
      },
      {
        "n": 19,
        "backend": "OptiX",
        "file": "19_look_hero.png",
        "stage": "look",
        "w": 1536,
        "h": 864,
        "spp": 40,
        "seconds": 18,
        "title": [
          "Dappled light",
          "斑驳树影"
        ],
        "notes": [
          "Pull the leaves towards the edge and darken damp limestone. Broken sunlight adds depth to the paving, but shadows weigh down the steps.",
          "把枝叶移向画框外，给洞石加吸水痕。树影打散了地面亮斑，但台阶下方的阴影过重。"
        ],
        "source": "courtyard/19_look_hero.py",
        "img": "courtyard/19_look_hero.jpg",
        "lint": []
      },
      {
        "n": 20,
        "backend": "OptiX",
        "file": "20_final_hero.png",
        "stage": "final",
        "w": 2560,
        "h": 1440,
        "spp": 64,
        "seconds": 49,
        "title": [
          "Full-resolution check",
          "全幅检查"
        ],
        "notes": [
          "Thin the shadow pattern, remove lingering palm leaves and soften salts on the pots. In the large render, cross joints almost disappear and the aloe tips look uniform.",
          "疏开树影，清除残余棕榈叶，减淡盆身盐渍。放大看横缝仍不清晰，芦荟叶尖过于整齐。"
        ],
        "source": "courtyard/20_final_hero.py",
        "img": "courtyard/20_final_hero.jpg",
        "lint": []
      },
      {
        "n": 21,
        "backend": "OptiX",
        "file": "21_final_hero.png",
        "stage": "final",
        "w": 2560,
        "h": 1440,
        "spp": 64,
        "seconds": 92,
        "title": [
          "Courtyard final",
          "庭院成片"
        ],
        "notes": [
          "Raise the mortar, adjust cross joints and add watering marks, ridged bark and cupped aloe leaves. Check ground contact at 2560 × 1440.",
          "抬高灰浆，校正横缝，加上盆底浇水痕、老藤树皮与弯曲的芦荟叶槽。按 2560 × 1440 检查地面接触。"
        ],
        "source": "courtyard/21_final_hero.py",
        "img": "../courtyard.jpg",
        "lint": []
      }
    ]
  }
};
