#pragma once
#include "cpu.h"

// (Switch X drops, Y sorts: as in TotK, #1458; VR's drop gesture presses the same one, runtime/vr/vr_input.c checks it)
enum { QUICK_DROP_BUTTON = 1 << 2, QUICK_BACK_BUTTON = 1 << 1 };

void rt_quick_drop_begin(Cpu *c);
void rt_quick_drop_menu(Cpu *c);
int quick_drop_hint_state(void);
