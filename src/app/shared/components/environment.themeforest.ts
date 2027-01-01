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
