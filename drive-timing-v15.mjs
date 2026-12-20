export {raceFrameSeconds} from './drive-timing.mjs?v=11';
export const FORWARD_SCALE=2;
export const SPEEDOMETER_MAX=36.5*FORWARD_SCALE;
export function followCamera(speed,portrait,hood,reduced){
 const a=Math.min(1,Math.max(0,Math.abs(speed)/SPEEDOMETER_MAX));
 const motion=reduced?0:a;
 if(hood)return {gap:0,height:.72,lead:17+21*a,fov:64+16*motion};
 return {gap:(portrait?5.4:4.5)+.76*motion,height:(portrait?1.95:1.70)+.18*motion,lead:9+22*a,fov:61+18*motion};
}
