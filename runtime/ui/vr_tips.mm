// BOTW VR's loading tips: while the game loads it shows a tip from its Tips/*.msbt tables (Message/Msg_<language>.
// product.ssarc in Pack/Bootup_<language>.pack); in VR those tips are these, the headset's controls and gestures (the
// Controls guide's, game_options.mm P_VR_GUIDE), in the game's text language: runtime/services/fs.c vr_tips_patch puts
// them in the tables, one in place of each of the game's tips, in turn. Translations: runtime/ui/i18n/<lang>.inc.
#include <stddef.h>
#include <stdint.h>
#include <string.h>

#include <string>
#include <vector>

#include "i18n.h"

namespace {
struct Tip { const char *title, *body; };
const Tip tips[] = {
    {"VR: Walking",
     "The left stick walks you where you look. Click it to crouch; hold the click down to run."},
    {"VR: Turning",
     "The right stick turns you: smoothly, in steps or with your head only. Push it up to jump."},
    {"VR: Inventory",
     "Click the right stick to open the inventory. Hold the click to look through the scope."},
    {"VR: Fighting",
     "With a weapon out, swing or thrust your hand: it slashes or stabs where your hand goes. The right trigger attacks too; hold it for a charged attack."},
    {"VR: Guarding",
     "Hold the left trigger to guard and lock on. Press it just before a hit lands to parry."},
    {"VR: Your weapons",
     "Grip over your right shoulder: your weapon out or away; over your left shoulder: the bow. Hold the grip there for their menus."},
    {"VR: The bow",
     "The right grip takes the bow out or puts it away; hold it for the bows' menu. With the bow out, hold the left grip for the arrows' menu."},
    {"VR: Shooting",
     "Draw the bow with the right trigger and let go to shoot. The arrow flies from your string hand through your bow hand."},
    {"VR: Hips",
     "Grip at your left hip: the rune. Hold the grip at your right hip to drop what that hand holds."},
    {"VR: Runes and map",
     "Y uses the rune; hold Y for the runes' menu. X opens the map."},
    {"VR: Throwing",
     "Carrying something? Let go of the right trigger to throw it, with your hand's swing."},
    {"VR: Your horse",
     "Cup both hands at your mouth and press both triggers to whistle for your horse."},
    {"VR: Buttons",
     "A accepts, talks, picks up and opens. A tap of B cancels or puts things away."},
    {"VR: Menus",
     "Tap the menu button to pause. Hold it for 0.6 s to open the Savage Wind overlay."},
    {"VR: Grabbing",
     "The left grip grabs and interacts with what is in front of you."},
    {"VR: All the controls",
     "The Controls guide, on the VR page of the options, lists every button and gesture."},
};

// UTF-8 to code points
std::vector<uint32_t> points(const char *s) {
    std::vector<uint32_t> out;
    for (const unsigned char *p = (const unsigned char *)s; *p;) {
        uint32_t c = *p++;
        int more = c >= 0xF0 ? 3 : c >= 0xE0 ? 2 : c >= 0xC0 ? 1 : 0;
        c &= more == 3 ? 0x07 : more == 2 ? 0x0F : more == 1 ? 0x1F : 0x7F;
        for (; more && (*p & 0xC0) == 0x80; more--) c = c << 6 | (*p++ & 0x3F);
        out.push_back(c);
    }
    return out;
}

// The body in lines as the game's own tips are (it does not wrap them): at most this many characters a line, the
// game's own tips' longest lines in each language (65-72 in the Latin ones, 42 in Korean, 24-26 in Japanese and
// Chinese, measured in 1.9.0's tables). Japanese and Chinese break between any two characters (not before a closing
// mark), the others between words.
std::vector<std::vector<uint32_t>> wrap(const std::vector<uint32_t> &s, const char *lang) {
    bool cjk = !strcmp(lang, "ja") || !strncmp(lang, "zh", 2);
    size_t width = cjk ? 24 : !strcmp(lang, "ko") ? 36 : !strcmp(lang, "th") ? 52 : !strcmp(lang, "ru") ? 56 : 62;
    std::vector<std::vector<uint32_t>> lines(1);
    if (cjk) {
        static const char32_t no_start[] = U"、。，．！？）」』】：；,.!?)";
        for (uint32_t c : s) {
            bool closing = false;
            for (const char32_t *q = no_start; *q; q++) closing |= c == (uint32_t)*q;
            if (lines.back().size() >= width && !closing) lines.emplace_back();
            lines.back().push_back(c);
        }
        return lines;
    }
    size_t i = 0;
    while (i < s.size()) {
        size_t j = i;
        while (j < s.size() && s[j] != ' ') j++;
        std::vector<uint32_t> word(s.begin() + (long)i, s.begin() + (long)j);
        while (word.size() > width) {   // (a word longer than a line)
            if (!lines.back().empty()) lines.emplace_back();
            lines.back().assign(word.begin(), word.begin() + (long)width);
            word.erase(word.begin(), word.begin() + (long)width);
            lines.emplace_back();
        }
        std::vector<uint32_t> &cur = lines.back();
        if (!cur.empty() && cur.size() + 1 + word.size() > width) lines.emplace_back(word);
        else {
            if (!cur.empty()) cur.push_back(' ');
            cur.insert(cur.end(), word.begin(), word.end());
        }
        i = j + 1;
    }
    return lines;
}

void put16(std::vector<uint16_t> &out, uint32_t c) {
    if (c >= 0x10000) {
        c -= 0x10000;
        out.push_back((uint16_t)(0xD800 | c >> 10)), out.push_back((uint16_t)(0xDC00 | (c & 0x3FF)));
    } else {
        out.push_back((uint16_t)c);
    }
}
}  // namespace

extern "C" int vr_tips_count(void) { return (int)(sizeof tips / sizeof *tips); }

// Tip i as the game's tips are written (UTF-16): its title, the title's end (tag 0e, group 0, type 4, no data), the body
// in lines, a NUL. Its length in code units (with the NUL) is returned; at most cap are written.
extern "C" size_t vr_tip_utf16(int i, uint16_t *out, size_t cap) {
    if (i < 0 || i >= vr_tips_count()) return 0;
    const char *lang = game_text_lang();
    std::vector<uint16_t> u;
    for (uint32_t c : points(tr_game(tips[i].title))) put16(u, c);
    u.insert(u.end(), {0x0E, 0, 4, 0});
    auto lines = wrap(points(tr_game(tips[i].body)), lang);
    for (size_t l = 0; l < lines.size(); l++) {
        if (l) u.push_back('\n');
        for (uint32_t c : lines[l]) put16(u, c);
    }
    u.push_back(0);
    for (size_t k = 0; k < u.size() && k < cap; k++) out[k] = u[k];
    return u.size();
}
