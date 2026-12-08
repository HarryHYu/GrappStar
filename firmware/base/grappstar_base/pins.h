// GrappStar base station D51 (fire-and-reel MVP): every ESP32-S3 DevKitC-1-N8 pin in one place. See WIRING.md.
// base/spec/D51.md section 7, except SW_INDEX: GPIO40, not 35 (electronics guide: 35 to 37 are octal PSRAM on R8
// modules). Everything else is free now (GPIO 8 and 9, the old AS5600 I2C, are kept free for a later magnet).
// Rules: ADC1 only for analog, no strapping pins (0, 3, 45, 46), not the native USB pins (19, 20), not the flash pins (26 to 32), not the octal PSRAM pins (35 to 37),
// not UART0 (43, 44), not the RGB LED (38 / 48).
#pragma once

// BTS7960 (wiper motor). D51: the DIRECTION picks the job, nothing shifts
#define PIN_RPWM      4    // wiper FORWARD (+1): cock, then run on to fire and reset (sprag #1 drives the big gear)
#define PIN_LPWM      5    // wiper BACKWARD (-1): take-up, tow, reel in, reload (the spincast rotor winds)
#define PIN_REN       6    // R_EN, 10 k pull-down to GND on the BTS7960 header
#define PIN_LEN       7    // L_EN, 10 k pull-down to GND on the BTS7960 header
#define PIN_WIPER_IS  1    // R_IS + L_IS tied, 1 k series, 680 R to GND (ADC1_CH0)

// Battery voltage: 3S + through 100 k to the pin, 22 k from the pin to GND (12.6 V reads 2.27 V)
#define PIN_VBAT      2    // ADC1_CH1

// Printed contacts: M3 screw head touching an M3 nut, one side to the pin, other side to GND. Internal pull-up:
// closed = LOW. Order = SwId in config.h.
#define PIN_SW_HOME   21   // SW_HOME: carriage on its front stop
#define PIN_SW_SEATED 41   // SW_SEATED: dart tail on the pusher (only readable with the carriage home)
#define PIN_SW_INDEX  40   // SW_INDEX: 6-bump cam on the outer coupler = the wiper angle encoder (no AS5600 in D51).
                           // Not GPIO35: on N8R8 / N16R8 modules GPIO35 to 37 carry the octal PSRAM. GPIO40 (JTAG MTDO,
                           // free while JTAG runs over USB) is a plain input on every DevKitC-1 variant
#define N_SW_PINS     3

#define PWM_HZ        20000
#define PWM_BITS      8
