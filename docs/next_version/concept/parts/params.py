"""All sizes of the concept in one place. Millimetres, newtons, degrees.
Mast frame: the screw axis is the z axis, z = 0 is the ground line of the screw, x points to the robot, y to its side.
The whole mast frame leans: its top goes LEAN degrees away from the robot (about the point where the screw enters the ground).
'seat' is the height of the drive cup's ceiling. The screw's head top touches it."""
LEAN = 15.0
# screw
L_SCREW, D_ROD, D_CORE, D_THREAD, PITCH = 300., 10., 16., 30., 20.
HT, PIN_Z, R_NECK, R_HEAD, R_BORE, SLOT_W, R_PIN = 136., 126., 12., 14.5, 6.5, 13., 21.
FORK_DX = 4.                           # the slot of the fork goes 4 mm past the axis, room for a leaning head
EYE_Z = 20.
PIN_ANG = (90., 270.)                  # two pins across the slot. The cup fits in two ways, half a turn apart (the program knows which: see CONCEPT.md)
# fork
FORK_Z0, FORK_Z1, R_FORK, MOUTH_X, MOUTH_Y = 72., 80., 25.5, -72., 56.
# carriage
SEAT_LOW, SEAT_DOCK, SEAT_HIGH = 128., 136., 512.
R_CUP, R_CUPIN, R_DOG, CUP_BOT = 25.5, 22., 17., -27.
FUN_Z, R_MOUTH, R_LIP, R_SKIRT, RING_WIRE = -44., 33., 26., 37.5, 5.
MOD, Z_PIN, Z_GEAR = 1.5, 20, 30
CD = MOD * (Z_PIN + Z_GEAR) / 2        # 37.5
R_P, P_X, P_Z = 22., 22., 66.          # top pulley, running radius
R_F, F_X, F_Z = 11., 55., 94.          # foot roller
MOTOR_FACE = 31.
# mast
RAIL_X, RAIL_Y, RAIL_D, RAIL_ID, RAIL_Z0, RAIL_Z1 = 50., 38., 12., 10., 66., 612.
PLATE_X0, PLATE_X1, PLATE_Z1 = 66., 71., 300.
ROD_X, ROD_Z, ROD_Y, SLIDE = 84., (104., 156.), 110., 42.
# winch
DR_X, DR_Z, DR_R, DR_W, DR_FL = 95., 250., 10., 34., 22.
# motor, 37 mm gear motor 131:1 with encoder. D = maker's data
M_D, M_LEN, M_GB, M_OFF, M_SHAFT, M_STALL, M_SHORT, M_LONG, M_RPM, M_AMP = 37., 73., 26.5, 7., 6., 4.41, 2.5, 1.0, 76., 5.5
# robot (a guess, a plain block)
ROB_X0, ROB_LEN, ROB_W, ROB_Z0, ROB_Z1, AXLE, WB, R_WHEEL, W_WHEEL, WHEEL_Y = 70., 380., 240., 92., 195., 110., 300., 75., 45., 152.
M_ROBOT = 17.
SPRING = 20.                            # N, lifts the carriage, two flat coil springs of 10 N
