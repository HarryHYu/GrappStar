// The launcher's page: the close-up and the moving side view of the gears.
import { $ } from './site.js';
import { bench } from './bench.js';
import { mechanism } from './mech.js';

mechanism($('.mech'));
bench($('.bench'), 'launcher');
