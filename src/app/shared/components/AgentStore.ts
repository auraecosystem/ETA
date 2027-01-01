@Injectable({ providedIn: 'root' })
export class CostOptimizerService {
  private readonly store = inject(AgentStore);

  readonly recommendations = computed(() => {
    const executions = this.store.executions();
    // Analyze expensive model usage, caching opportunities, batch patterns
    return this.generateRecommendations(executions);
  });
}
@Injectable({ providedIn: 'root' })
export class AgentStore {
  // Private mutable state
  private readonly _agents = signal<Agent[]>([]);
  private readonly _executions = signal<AgentExecution[]>([]);
  private readonly _metrics = signal<SystemMetrics>(defaultMetrics);

  // Public read-only exposure — components can't mutate directly
  readonly agents = this._agents.asReadonly();
  readonly executions = this._executions.asReadonly();
  readonly metrics = this._metrics.asReadonly();

  // Computed derived state — memoized, recalculates only on dependency change
  readonly activeAgents = computed(() =>
    this._agents().filter(a => a.status === 'active')
  );

  readonly totalCost = computed(() =>
    this._executions().reduce((sum, e) => sum + e.cost, 0)
  );

  readonly executionStats = computed<ExecutionStats>(() => {
    const execs = this._executions();
    const completed = execs.filter(e => e.status === 'completed');
    return {
      total: execs.length,
      successRate: completed.length / execs.length,
      avgDuration: avg(completed.map(e => e.duration)),
      totalTokens: execs.reduce((sum, e) => sum + e.tokens, 0),
    };
  });
}
@Component({
  selector: 'app-agent-monitor',
  standalone: true,
  imports: [ExecutionTimeline, AgentQueuePanel, MetricsPanel],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    @for (agent of activeAgents(); track agent.id) {
      <app-execution-timeline [agent]="agent" />
    }
  `
})
export class AgentMonitorComponent {
  private readonly store = inject(AgentStore);
  readonly activeAgents = this.store.activeAgents;
}
// In environment.themeforest.ts — the $59 template tier
export const environment = {
  mockMode: true,
  realTimeWebSocket: true, // Mock ticker, no actual WS server needed
  features: {
    orchestrationPlanner: true,
    complianceAudit: true,
    halluccinationDetection: true,
    // All 10 showcase features work with zero backend
  }
};
