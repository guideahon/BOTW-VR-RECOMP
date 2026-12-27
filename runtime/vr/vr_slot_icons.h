// The body slots' guide: the pictures of what is at each slot (vr_slot_icons.c)
#pragma once
#include <stdbool.h>
#include <stdint.h>

#define VR_ICON_SIZE 160
enum { VR_ICON_WEAPON, VR_ICON_BOW, VR_ICON_SLATE, VR_ICONS };

void vr_slot_icons_want(const char *weapon, const char *bow);   // the actors' names; "" for none (the game's thread)
uint32_t vr_slot_icons_state(void);                             // changes with the pictures
bool vr_slot_icon_ready(int i);
void vr_slot_icons_copy(uint8_t *p, uint32_t faded, bool bgr);
