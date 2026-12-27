// Difference between the projected next appraisal and its observed, dated anchor.
// It is not a transfer fee, discount, or realized saving.
export function projectedDifference(p) {
  if (!p || ![p.forecastMedianEUR,p.priorMarketEUR].every(v=>Number.isFinite(v)&&v>0)) return null;
  return p.forecastMedianEUR-p.priorMarketEUR;
}
