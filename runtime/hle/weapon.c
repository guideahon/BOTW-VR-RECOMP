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
int vr_weapon_swing_element(uint64_t weapon);   // the mode to leave, -1 none
void vr_magic_aim(uint64_t weapon, float *m, float *vel);
#endif

uint32_t rt_weapon_mode_reset(uint64_t weapon, uint32_t none) {
#ifdef SW_VR
    int mode = vr_weapon_swing_element(weapon);
    if (mode >= 0) return (uint32_t)mode;
#endif
    (void)weapon;
    return none;
}

// A magic rod's spell about to leave (tools/patches.py _magic_aim, main+0x642278): the matrix it is made at (3x4,
// row-major) and its velocity. The VR mode turns both to where the player looks.
void rt_magic_aim(uint64_t weapon, float *m, float *vel) {
#ifdef SW_VR
    vr_magic_aim(weapon, m, vel);
#else
    (void)weapon, (void)m, (void)vel;
#endif
}
