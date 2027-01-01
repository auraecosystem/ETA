// src/app/shared/components/index.ts
export * from './agent-network/agent-network';
export * from './circular-gauge/circular-gauge';
export * from './execution-timeline/execution-timeline';
export * from './wave-canvas/wave-canvas';
// ... 27 more

// In any feature component:
import { AgentNetwork, CircularGauge, WaveCanvas } from '@app/shared/components';
