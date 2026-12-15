# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the offline still atlas directly from the source edition."""
from pathlib import Path
import json,math
root=Path(__file__).resolve().parents[1]
# Sections run towards Carfax. Each line names a plate, a title and a field note.
SECTIONS=[
 ('Magdalen Bridge','桥上西望',[
  ('images/bridge','Across the Cherwell','隔着 River Cherwell，Magdalen College 的 Great Tower 从树梢间露出来。桥面上的灯影沿人行道一直伸到西岸。')]),
 ('Bodley and Garner Gate','门楼三龛',[
  ('carvings/magdalen','The reader','左龛的读书人低头看书，石刻的双栏排版顺着书页起伏。这尊像是为牛津版创作的。'),
  ('carvings/dial','The dial maker','右龛的制盘师双手托起刻度圆盘。衣褶与读书人呼应，圆环则将背后的石龛框入画面。'),
  ('carvings/oxlip','The oxlip panel','中龛以花枝代替人物。盾形浅浮雕上的嫩芽延续了上方的花叶纹。三龛都与实景不同。')]),
 ('Botanic Garden','石门与半身像',[
  ('carvings/danby','Danby Gate','人物的领褶、斜披布与长靴分别由不同截面构成。石柱上的粗凿面把视线引向龛内。'),
  ('carvings/founder','The Earl of Danby','抬头看门楣上方，丹比伯爵半身像藏在两侧圆饰之间。')]),
 ('Examination Schools','拱门与内院',[
  ('images/schools','The north entrance','北门深嵌在两扇大窗之间。沿立面走，入口上方的两组人物逐渐分开。'),
  ('carvings/schools','Two ceremonies','一块盾饰分隔口试与授位场景。窄小的开间限制了人物的进深。'),
  ('carvings/viva','The viva','背向街道的应试者站在两张桌子之间。几个人物的帽檐和目光略有倾斜。'),
  ('images/quad','Inside the gates','从铁门往里看，铺地、草坪和尽头的窗轴对齐。')]),
 ('The Queen’s College','圆顶与柱廊',[
  ('images/queens','The south range','从街对面斜望，圆顶、柱廊和两翼的山花依次展开。'),
  ('images/kerb','Looking back east','从路缘回望，同一座门楼的倒影沿积水分成了几段。'),
  ('images/screen','The south screen','站到轴线上，南侧拱门与内院入口重叠。'),
  ('carvings/caroline','Queen Caroline','穿过石柱间的空隙，能看到卡罗琳王后身后的庭院。'),
  ('carvings/crown','Crown and sceptre','远处只剩一道剪影的王冠，在这里能辨认出珠饰与小拱。'),
  ('carvings/allegory','Above the cornice','从烟囱之间望向天际线，屋顶寓意像的衣纹在阴天里仍有层次。'),
  ('images/court','Front Quad','走过门楼，钟亭回到画面中心，灯光从侧翼窗中透出。'),
  ('images/cloister','A view from the cloister','回廊内向南回望。石墙遮住了高街，穹顶依然可见。')]),
 ('University College','北门与两院',[
  ('images/univ','North range','第一排窗洞、主门与屋顶山墙沿街错落排列。'),
  ('images/entrance','The north gate','沿中轴望进深门洞，可以看见内侧草坪的亮色。'),
  ('carvings/mary','Mary II','Radcliffe Quad 里的玛丽二世像高托宝球，衣摆的斜线把重心引向一侧。'),
  ('images/main','Main Quad','从主院向北看，街上的灰色天空出现在拱门尽头。'),
  ('carvings/anne','Queen Anne','安妮女王的右手保留握持姿势，权杖留空。'),
  ('carvings/james','James II','转到主院的另一面，詹姆斯二世站在高窗之间。'),
  ('images/aerial','Two colleges, one street','从 University College 南侧俯瞰。两座学院隔街相望，门洞、庭院和檐口的关系在雾中展开。')]),
 ('St Mary’s','尖塔与南门廊',[
  ('images/mary','A spire above the High','从东面接近，尖塔越过高窗与侧廊，出现在屋顶之后。'),
  ('images/porch','The south porch','扭转的石柱托起山花，栏杆后方是有进深的拱顶。'),
  ('carvings/porch','Wheat and stone','山花两侧的麦穗石瓶和花饰为原创。这里改动了现实中有后来重刻作品的位置。'),
  ('carvings/madonna','Madonna and Child','中央保留圣母子题材，手势、衣纹与贝壳形石龛均为模型中的独立塑造。')]),
 ('Oriel College','凸窗与壁龛',[
  ('images/oriel','The High Street elevation','从教堂一侧转身，凸窗两侧的雕像与上层的壁龛组成一条竖轴。'),
  ('carvings/kings','The two kings','相邻两龛的投影深浅不同。窗棂与王袍的竖线彼此呼应。'),
  ('carvings/oriel','The upper niche','近看上层人物的短驳领与两侧扭柱。人物相貌经过概括。')]),
 ('Brasenose College','街角与山墙',[
  ('images/brasenose','West along the High','雨后的高街向西收窄，前方尖塔被连续的凸窗框住。'),
  ('images/gate','The High Street gate','靠近门楼后，窗间细柱、滴水线和石砌门洞依次进入视野。')]),
 ('All Saints’ Church','教堂改作图书馆',[
  ('images/lincoln','Lincoln College Library','站在 Turl Street 街口仰望，目光从拱窗移到钟亭，再到尖塔。如今这座旧教堂是 Lincoln College Library。')]),
 ('Covered Market','店面与拱廊',[
  ('images/market','New Parade','从高街看过去，蓝色吊牌标出藏在连续店面间的入口。'),
  ('images/avenue','Avenue 3','三号通道里天花板忽然压低，明亮的拱廊只在尽头露出一角。'),
  ('images/arcade','Under the rooflights','旧书、茶具与吊篮沿着第三条通道摆开。店名、商品和店铺组合为创作设定。'),
  ('images/clock','The market clock','吊灯、屋架与时钟沿着同一条通道排列。檐下的日光与暖灯落在湿地砖上。')]),
 ('Carfax','十字路口的钟塔',[
  ('images/carfax','St Martin’s Tower','走到街口，钟塔的蓝色表盘正对高街。向东回看，学院和市场顺着弯道隐入远处。')])
]
def render():
    poses=json.loads((root/'data/plates.json').read_text('utf8'))
    guide=json.loads((root/'data/guide.json').read_text('utf8'))
    entries=[]
    for n,(en,zh,items) in enumerate(SECTIONS):
        for key,title,note in items:
            if not (root/'docs'/(key+'.jpg')).is_file():raise FileNotFoundError(key)
            camera=poses[key]
            assert 0<=camera['heading']<=360 and -90<=camera['pitch']<=90
            assert abs(sum(x*x for x in camera['wxyz'])-1)<.00001
            assert all(math.isfinite(x) for x in camera['xyz']) and camera['lens_mm']>0
            entries.append(dict(id=key,title=title,text=note,part=n,en=en,zh=zh,**camera))
    assert len(entries)==len(poses)==len(set(x['id'] for x in entries))==40
    payload=json.dumps(dict(photos=entries,route=guide['route'],blocks=guide['blocks']),
                       ensure_ascii=False,allow_nan=False,separators=(',',':'))
    assert '<' not in payload
    template=Path(__file__).with_suffix('.html').read_text('utf8')
    assert template.count('__ATLAS_DATA__')==1
    return template.replace('__ATLAS_DATA__',payload)
if __name__=='__main__':
    dest=root/'Oxford-Atlas.html'
    dest.write_bytes(render().encode('utf8'))
    print(dest.name, dest.stat().st_size, 'bytes')
