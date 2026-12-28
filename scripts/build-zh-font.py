"""Create a static TTF for Roku using fontTools and the OFL Noto Sans SC from google/fonts."""
from pathlib import Path
import sys
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib.instancer import instantiateVariableFont
import zlib

root = Path(__file__).resolve().parents[1]
source = Path(sys.argv[1])
font = TTFont(source, recalcTimestamp=False)
# Common GB2312 and Big5 text, both forms of Chinese, Latin, kana and punctuation.
points = set()
for codec in ['gb2312','big5']:
    for a in range(0xa1,0xff):
        for b in range(0x40,0xff):
            points.update(map(ord, bytes([a,b]).decode(codec, errors='ignore')))
for a,b in [(32,0x024f),(0x2000,0x206f),(0x3000,0x312f),(0xff01,0xffef),(0x2600,0x266f),(0x400,0x45f),(0x370,0x3ff)]:
    points.update(range(a,b+1))
points.update(map(ord, '囧喵嗯嘛哇啦喔噢哎诶嘞喂啥哼字幕測試测试簡繁體简体中文你好世界你好，。！？「」裏裡里臺台灣湾'))
opt = subset.Options()
opt.hinting=False
opt.layout_features=[]
opt.drop_tables += ['BASE','vhea','vmtx','VORG','DSIG','GPOS','GSUB','GDEF','STAT']
s=subset.Subsetter(options=opt)
s.populate(unicodes=points)
s.subset(font)
instantiateVariableFont(font, {'wght':400}, inplace=True)
names={1:'Moonfin Han', 2:'Regular', 3:'Moonfin Han Regular 1.0', 4:'Moonfin Han Regular', 6:'MoonfinHan-Regular', 16:'Moonfin Han',17:'Regular'}
for n in font['name'].names:
    if n.nameID in names:
        n.string=names[n.nameID].encode(n.getEncoding())
out=root/'fonts'/'SubtitleFallback.ttf'
font.save(out)
font=TTFont(out)
assert 'fvar' not in font and 'glyf' in font
assert set(map(ord, '字幕測試测试簡繁體简体中文你好世界你好，。！？「」ABC123')) <= set(font.getBestCmap())
print('Font:',len(font.getBestCmap()),'codepoints,',out.stat().st_size,'bytes, compressed',len(zlib.compress(out.read_bytes(),9)))
