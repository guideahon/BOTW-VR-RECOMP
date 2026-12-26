// A bound actor right after its matrix was made from its parent's bone (tools/patches.py _weapon_bind, main+0x1525fb8:
// the weapon in Link's hand from his Weapon_ bone), before its model and its physics (the attack sensor among them)
// take it (docs/vr/re-notes.md). The VR mode (make VR=1) moves a weapon in Link's hand with the hand; otherwise
// nothing happens.
#include <stdbool.h>
#include <stdint.h>

#ifdef SW_VR
void vr_weapon_bind(uint64_t actor);
#endif

void rt_weapon_bind(uint64_t actor) {
#ifdef SW_VR
    vr_weapon_bind(actor);
#else
    (void)actor;
#endif
}

// A weapon's attack step about to read its attack sensor's set-up (tools/patches.py _weapon_attack, main+0x7b1690;
// docs/vr/re-notes.md). The VR mode turns the sensor of the weapon in Link's hand on while it is swung.
#ifdef SW_VR
void vr_weapon_attack(uint64_t weapon);
#endif

void rt_weapon_attack(uint64_t weapon) {
#ifdef SW_VR
    vr_weapon_attack(weapon);
#else
    (void)weapon;
#endif
}

// A weapon's attack mode at the end of its frame, about to go back to `none` (tools/patches.py _weapon_mode_reset,
// main+0x7ab340; docs/vr/re-notes.md). The VR mode shows the AI of an elemental weapon a swing there.
#ifdef SW_VR
bool vr_weapon_swing_element(uint64_t weapon);
#endif

uint32_t rt_weapon_mode_reset(uint64_t weapon, uint32_t none) {
#ifdef SW_VR
    if (vr_weapon_swing_element(weapon)) return 2;
#endif
    (void)weapon;
    return none;
}
