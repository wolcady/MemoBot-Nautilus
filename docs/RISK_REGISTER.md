# Risks
- R001: RC API changes; pin version after compatibility test.
- R002: Concurrent resource contention; measure locally.
- R003: Accidental live orders; paper-only architecture and no live credentials.
- R004: CI billing; verify free quota before enabling workflows.
- R005: Binance public market-data availability may be restricted by region or runner IP; classify denial and never bypass. Local verification remains deferred to CMP.
- R006: Binance routed WebSocket migration and Nautilus v1.231.0 connection latch issue (#5387); validate native adapter before accepting live data integration; raw transport PASS is not native integration proof.
