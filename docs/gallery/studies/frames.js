const studies = {
  "alpine": {
    "baseline": 4,
    "frames": [
      {
        "n": 1,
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
        "file": "04_final_hero.png",
        "stage": "final",
        "w": 1600,
        "h": 900,
        "spp": 40,
        "seconds": 85,
        "title": [
          "Previous cover",
          "上一版成片"
        ],
        "notes": [
          "Add fine displacement and side light. This was the previous gallery image.",
          "加入细碎地形和侧光，保留上版作品集使用的画面。"
        ],
        "source": "alpine/04_final_hero.py",
        "img": "alpine/04_final_hero.jpg",
        "lint": []
      },
      {
        "n": 5,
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
        "file": "13_final_hero.png",
        "stage": "final",
        "w": 2560,
        "h": 1440,
        "spp": 64,
        "seconds": 275,
        "title": [
          "Final frame",
          "最终成片"
        ],
        "notes": [
          "Retain the 41 mm view, terrain and sky of round 12 for a 2560 × 1440 render with a 64-sample limit.",
          "沿用第 12 轮的 41 毫米视角、山体和天光，按 2560 × 1440、64 采样上限渲染。"
        ],
        "source": "alpine/13_final_hero.py",
        "img": "../alpine.jpg",
        "lint": []
      }
    ]
  },
  "courtyard": {
    "baseline": 8,
    "frames": [
      {
        "n": 1,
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
        "file": "08_final_hero.png",
        "stage": "final",
        "w": 1600,
        "h": 900,
        "spp": 40,
        "seconds": 21,
        "title": [
          "Previous cover",
          "上一版成片"
        ],
        "notes": [
          "This was the previous gallery image. The space behind the arches still looks empty.",
          "保存上版作品集画面。拱廊后方缺少空间层次。"
        ],
        "source": "courtyard/08_final_hero.py",
        "img": "courtyard/08_final_hero.jpg",
        "lint": []
      },
      {
        "n": 9,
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
        "file": "15_final_hero.png",
        "stage": "final",
        "w": 2560,
        "h": 1440,
        "spp": 64,
        "seconds": 250,
        "title": [
          "Final frame",
          "最终成片"
        ],
        "notes": [
          "Keep the previous view. Fine-tune glaze roughness, sky fill and vignette for the 2560 × 1440 frame with a 64-sample limit.",
          "保留上一轮机位，轻调釉砖粗糙度、环境补光和暗角，按 2560 × 1440、64 采样上限出图。"
        ],
        "source": "courtyard/15_final_hero.py",
        "img": "../courtyard.jpg",
        "lint": []
      }
    ]
  }
};
