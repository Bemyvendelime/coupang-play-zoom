# 아이콘 만드는 법

## 파일

| 파일 | 내용 |
| --- | --- |
| `glyph.svg` | 아이콘 모양 원본. 재생 삼각형과 바깥을 향한 꺾쇠 두 개 |
| `glyph-liquid-metal.png` | `glyph.svg` 에 액체 금속 재질을 입힌 렌더 (1024px, 배경 투명) |
| `icon-master-1024.png` | 검은 타일 위에 올린 완성본 |
| `alternates/` | 같은 모양의 다른 재질 두 가지(은빛 물결, 흰 타일)와 비교표 `compare.png` |
| `tools/` | 렌더와 합성에 쓴 스크립트 |

## 재질

[Paper Shaders](https://github.com/paper-design/shaders)(Apache-2.0)의 liquid metal 셰이더로 렌더했습니다. [liquid-logo](https://github.com/paper-design/liquid-logo) 사이트가 쓰는 것과 같은 효과입니다. 셰이더 코드는 이 저장소에 넣지 않았습니다.

렌더에 쓴 값:

| 값 | 설정 |
| --- | --- |
| repetition | 2.5 |
| softness | 0.12 |
| shiftRed, shiftBlue | 0.35 |
| distortion | 0.12 |
| contour | 0.6 |
| angle | 70 |
| frame | 3200 |

`alternates/` 의 은빛 물결은 repetition 6, softness 0.05, shift 0.06, distortion 0.2, contour 0.8, angle 90, frame 8800 입니다. 흰 타일은 위 완성본 렌더의 색을 뒤집어 `compose.py` 의 `light` 모드로 합성했습니다.

## 다시 만들기

`tools/` 폴더에서 실행합니다. 크롬과 Python(Pillow)이 필요합니다.

```bash
# 1. 셰이더 패키지를 받아 tools/shaders 에 풉니다
npm pack @paper-design/shaders@0.0.84
tar xzf paper-design-shaders-0.0.84.tgz
mv package/dist shaders

# 2. glyph.svg 를 tools/g1.svg 로 복사하고 로컬 서버를 띄웁니다
cp ../glyph.svg g1.svg
mkdir -p out
python server.py 8765 &

# 3. 화면 없는 크롬으로 렌더합니다 (out/r1_f3200.png 가 생깁니다)
bash run.sh "src=g1.svg&frames=3200&sr=0.35&sb=0.35&rep=2.5&soft=0.12&dist=0.12&cont=0.6&angle=70" r1 50

# 4. 타일에 올리고 16, 32, 48, 128px 로 내보냅니다 (끝에 light 를 붙이면 흰 타일)
python compose.py out/r1_f3200.png out/set
```

16px 과 32px 은 물결 무늬가 뭉개져서, 같은 모양을 굵게 그린 단색 판을 씁니다(`compose.py` 의 `flat_glyph`).
