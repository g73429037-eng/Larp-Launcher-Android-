# Aplica a marca Larp Launcher no codigo do LeviLauncher (versoes 1.6.x e 1.7.x).
# Rodar na raiz do repositorio. Precisa do arquivo 254.jpg na raiz.
import re, glob, os
from PIL import Image

R = 'app/src/main/res'
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)
def aviso(m): print('AVISO:', m)

img = Image.open('254.jpg').convert('RGB')

# nome
for f in glob.glob(R + '/values*/strings.xml'):
    wr(f, rd(f).replace('>LeviLauncher<', '>Larp Launcher<'))
g = rd('app/build.gradle').replace('"LeviLauncher Beta"', '"Larp Launcher Beta"')

# Discord SDK privado: sem o .aar o app nao compila. Troca por um stub (Discord fica desligado).
aar = 'app/libs/discord_partner_sdk.aar'
if "files('libs/discord_partner_sdk.aar')" in g and not os.path.exists(aar):
    g = re.sub(r"[ \t]*implementation files\('libs/discord_partner_sdk\.aar'\)\n", '', g)
    d = 'app/src/main/java/com/discord/socialsdk'
    os.makedirs(d, exist_ok=True)
    wr(d + '/DiscordSocialSdkInit.java',
       'package com.discord.socialsdk;\n\n'
       'public final class DiscordSocialSdkInit {\n'
       '    private DiscordSocialSdkInit() {}\n'
       '    public static void setEngineActivity(android.app.Activity activity) {}\n'
       '}\n')
    print('Discord SDK substituido por stub')
wr('app/build.gradle', g)

# logo e icones
img.resize((512, 512), Image.LANCZOS).save(R + '/drawable/ic_leaf_logo.png')
for d, s in {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}.items():
    p = f'{R}/mipmap-{d}'
    if os.path.isdir(p):
        img.resize((s, s), Image.LANCZOS).save(p + '/ic_launcher.png')

# cores verde -> azul
m = {'#4AE0A0': '#60A5FA', '#1B5E20': '#1D4ED8', '#2E7D32': '#3B82F6', '#E8F5E9': '#E4ECF9',
     '#F8FFF0': '#EEF3FB', '#F1F8E9': '#FFFFFF', '#1A3A2A': '#14213F'}
for f in glob.glob(R + '/**/*.xml', recursive=True):
    s = rd(f); o = s
    for a, b in m.items():
        s = re.sub(a, b, s, flags=re.I)
    if s != o: wr(f, s)

f = R + '/values-night/colors.xml'
if os.path.exists(f):
    s = rd(f)
    s = (s.replace('name="background">#000000', 'name="background">#060A16')
          .replace('name="surface">#0A0A0A', 'name="surface">#0D1428')
          .replace('name="surface_variant">#1A1A1A', 'name="surface_variant">#141D38'))
    wr(f, s)

# cor de fundo do icone (precisa ser um recurso de cor, nao um hex solto)
wr(R + '/values/egzodz_colors.xml', '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="egzodz_icon_bg">#060A16</color>\n</resources>\n')

# icone adaptativo
f = R + '/mipmap-anydpi-v26/ic_launcher.xml'
if os.path.exists(f):
    s = rd(f)
    s = (s.replace('@color/ic_launcher_adaptive_back', '@color/egzodz_icon_bg')
          .replace('<inset android:drawable="@drawable/ic_leaf_logo" android:inset="26.0%" />',
                   '<inset android:drawable="@drawable/ic_leaf_logo" android:inset="12.0%" />'))
    wr(f, s)

# cartao principal com a foto de fundo (nao derruba o build se o layout mudar)
os.makedirs(R + '/drawable-xxxhdpi', exist_ok=True)
img.resize((512, 512), Image.LANCZOS).save(R + '/drawable-xxxhdpi/egzodz_hero.png')
wr(R + '/drawable/egzodz_hero_overlay.xml', '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <gradient android:angle="270" android:startColor="#CC080E20" android:endColor="#59080E20" />
</shape>
''')
f = R + '/layout/activity_main.xml'
s = rd(f)
tag = '<com.google.android.material.card.MaterialCardView android:id="@+id/main_card"'
i = s.find(tag)
if i < 0 or 'egzodz_hero' in s:
    aviso('cartao principal nao alterado (layout diferente)')
else:
    j = s.find('>', i) + 1
    k = s.find('</com.google.android.material.card.MaterialCardView>', j)
    bg = ('<ImageView android:layout_width="match_parent" android:layout_height="match_parent" '
          'android:contentDescription="@null" android:importantForAccessibility="no" '
          'android:scaleType="centerCrop" android:src="@drawable/egzodz_hero" />'
          '<View android:layout_width="match_parent" android:layout_height="match_parent" '
          'android:background="@drawable/egzodz_hero_overlay" />')
    inner = s[j:k]
    inner = re.sub(r'@color/(accent_text|text_primary)', '#FFFFFF', inner)
    inner = inner.replace('@color/text_secondary', '#CBD5E6')
    wr(f, s[:j] + bg + inner + s[k:])

# tema branco por padrao (o usuario ainda pode mudar nos Ajustes do launcher)
f = 'app/src/main/java/org/levimc/launcher/util/ThemeManager.java'
if os.path.exists(f):
    s = rd(f)
    s2 = re.sub(r'getInt\(THEME_MODE_KEY, MODE_(FOLLOW_SYSTEM|DARK)\)', 'getInt(THEME_MODE_KEY, MODE_LIGHT)', s)
    if s2 == s: aviso('tema padrao nao alterado')
    wr(f, s2)
print('Larp Launcher: marca aplicada')
