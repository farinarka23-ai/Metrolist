"""Branding Rinn MP: nama, warna tema, ikon. Dijalankan saat build."""
import re
import sys
from pathlib import Path

NAME, PACKAGE, COLOR = "Rinn MP", "com.rinn.mp", "7C3AED"
KT_GREETING = r'''package com.metrolist.android.ui.components

import android.content.Context
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import java.util.Calendar
import java.util.TimeZone

@Composable
fun RinnGreeting() {
    val context = LocalContext.current
    val streak = remember { updateRinnStreak(context) }
    val hour = remember { Calendar.getInstance().get(Calendar.HOUR_OF_DAY) }
    val greeting =
        when (hour) {
            in 4..10 -> "Selamat pagi"
            in 11..14 -> "Selamat siang"
            in 15..17 -> "Selamat sore"
            else -> "Selamat malam"
        }
    val primary = MaterialTheme.colorScheme.primary
    val tertiary = MaterialTheme.colorScheme.tertiary
    Row(
        modifier =
            Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp, vertical = 8.dp)
                .clip(RoundedCornerShape(24.dp))
                .background(Brush.linearGradient(listOf(primary.copy(alpha = 0.35f), tertiary.copy(alpha = 0.2f))))
                .padding(horizontal = 20.dp, vertical = 16.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(greeting, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
            Text(
                "Mau dengerin apa hari ini?",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text("\uD83D\uDD25", fontSize = 26.sp)
            Text("$streak hari", style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.SemiBold)
        }
    }
}

private fun updateRinnStreak(context: Context): Int {
    val prefs = context.getSharedPreferences("rinn_streak", Context.MODE_PRIVATE)
    val now = System.currentTimeMillis()
    val today = (now + TimeZone.getDefault().getOffset(now)) / 86_400_000L
    val last = prefs.getLong("last_day", -1L)
    var streak = prefs.getInt("streak", 0)
    if (last != today) {
        streak = if (last == today - 1) streak + 1 else 1
        prefs.edit().putLong("last_day", today).putInt("streak", streak).apply()
    }
    return streak
}
'''


def sub(path, pattern, repl):
    p = Path(path)
    text, n = re.subn(pattern, repl, p.read_text(encoding="utf-8"))
    if not n:
        sys.exit(f"Pola tidak ditemukan di {path}: {pattern}")
    p.write_text(text, encoding="utf-8", newline="\n")


sub("shared/src/commonMain/composeResources/values/strings.xml",
    r'(name="app_name(?:_debug)?" translatable="false">)[^<]*<', rf"\g<1>{NAME}<")
sub("androidApp/build.gradle.kts", r'applicationId = "[^"]+"', f'applicationId = "{PACKAGE}"')
sub("desktopApp/src/jvmMain/kotlin/com/metrolist/desktop/Main.kt",
    r'val appTitle = if \(BuildConfig\.DEBUG\) "[^"]*" else "[^"]*"',
    f'val appTitle = if (BuildConfig.DEBUG) "{NAME} Debug" else "{NAME}"')
sub("shared/src/commonMain/kotlin/com/metrolist/shared/ui/theme/CommonTheme.kt",
    r"val DefaultThemeColor = Color\(0xFF\w{6}\)", f"val DefaultThemeColor = Color(0xFF{COLOR})")

# Ikon Android
R = "M352 736V288h166a128 128 0 0 1 0 256H352M500 544l172 192"
WAVE = "M740 350v130M818 385v60M230 440v144"


def stroke(d, width, alpha=1):
    return (f'<path android:pathData="{d}" android:strokeColor="#FFFFFF" android:strokeAlpha="{alpha}" '
            f'android:strokeWidth="{width}" android:strokeLineCap="round" android:strokeLineJoin="round"/>')


vector = ('<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" '
          'android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">'
          '<group android:scaleX="0.095" android:scaleY="0.095" android:translateX="4.2" android:translateY="5.4">'
          + stroke(R, 84) + stroke(WAVE, 44, 0.75) + "</group></vector>\n")
background = ('<shape xmlns:android="http://schemas.android.com/apk/res/android">'
              f'<gradient android:angle="315" android:startColor="#{COLOR}" android:endColor="#EC4899"/></shape>\n')
res = Path("androidApp/src/main/res/drawable")
for name, xml in (("ic_launcher_foreground", vector), ("ic_launcher_monochrome", vector),
                  ("app_icon_original_background", background)):
    (res / f"{name}.xml").write_text(xml, encoding="utf-8")


# Beranda: kartu sapaan + streak harian (Android)
Path("androidApp/src/main/kotlin/com/metrolist/android/ui/components/RinnGreeting.kt").write_text(
    KT_GREETING, encoding="utf-8", newline="\n")
home = Path("androidApp/src/main/kotlin/com/metrolist/android/ui/screens/HomeScreen.kt")
anchor = "                    else -> {\n                        item {\n                            ChipShelf("
text = home.read_text(encoding="utf-8")
if text.count(anchor) != 1:
    sys.exit("Titik sisip HomeScreen tidak ditemukan")
text = text.replace(anchor, "                    else -> {\n                        item(key = \"rinn_greeting\") {\n"
                    "                            com.metrolist.android.ui.components.RinnGreeting()\n                        }\n"
                    "                        item {\n                            ChipShelf(")
home.write_text(text, encoding="utf-8", newline="\n")


# Preset gaya suara: Slowed / Normal / Nightcore (Android + Windows)
tp = Path("shared/src/commonMain/kotlin/com/metrolist/shared/ui/components/TempoPitchControls.kt")
anchor = "    Column(Modifier.verticalScroll(rememberScrollState())) {\n        TempoPitchSlider(\n            label = speedLabel,"
text = tp.read_text(encoding="utf-8")
if text.count(anchor) != 1:
    sys.exit("Titik sisip TempoPitchControls tidak ditemukan")
chips = (
    "    Column(Modifier.verticalScroll(rememberScrollState())) {\n"
    "        Row(Modifier.fillMaxWidth().padding(bottom = 8.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {\n"
    "            listOf(\"Slowed\" to 0.85f, \"Normal\" to 1f, \"Nightcore\" to 1.25f).forEach { (name, v) ->\n"
    "                TextButton(\n"
    "                    onClick = {\n"
    "                        if (speedEnabled) applySpeed(v)\n"
    "                        if (!varispeed) onPitchChange?.invoke(v)\n"
    "                    },\n"
    "                    shapes = ButtonDefaults.shapes(),\n"
    "                ) { Text(name) }\n"
    "            }\n"
    "        }\n"
    "        TempoPitchSlider(\n            label = speedLabel,"
)
tp.write_text(text.replace(anchor, chips), encoding="utf-8", newline="\n")

# Ikon Windows (hanya jika Pillow tersedia; dibaca oleh scripts/gen_icons.py)
if "--desktop" in sys.argv:
    from PIL import Image, ImageDraw

    img = Image.new("RGBA", (1024, 1024))
    d = ImageDraw.Draw(img)

    def line(points, width):
        d.line(points, fill="white", width=width, joint="curve")
        for x, y in (points[0], points[-1]):
            d.ellipse((x - width / 2, y - width / 2, x + width / 2, y + width / 2), fill="white")

    line([(352, 736), (352, 288), (518, 288)], 84)
    d.arc((348, 246, 688, 586), -90, 90, fill="white", width=84)
    line([(518, 544), (352, 544)], 84)
    line([(500, 544), (672, 736)], 84)
    for x, top, bottom in ((740, 350, 480), (818, 385, 445), (230, 440, 584)):
        line([(x, top), (x, bottom)], 44)

    out = Path("desktopApp/src/desktopMain/resources")
    img.resize((512, 512), Image.LANCZOS).save(out / "logo.png")
    (out / "logo.svg").unlink(missing_ok=True)
    r, g, b = (int(COLOR[i:i + 2], 16) for i in (0, 2, 4))
    sub("scripts/gen_icons.py", r"ICON_COLOR = \([^)]*\)", f"ICON_COLOR = ({r}, {g}, {b}, 255)")

print("Branding selesai")
