<template>
  <div class="mira-visual" aria-label="Mira AI interview workspace visual">
    <div class="mira-visual__grid" aria-hidden="true"></div>

    <div class="mira-visual__panel mira-visual__panel--main">
      <div class="mira-visual__panel-head">
        <span></span>
        <span></span>
        <span></span>
        <strong>Interview Runtime</strong>
      </div>
      <div class="mira-visual__stage">
        <div>
          <p>Candidate context</p>
          <h3>Resume + JD + GitHub</h3>
        </div>
        <span>LIVE</span>
      </div>
      <div class="mira-visual__timeline">
        <i style="--h: 34%"></i>
        <i style="--h: 58%"></i>
        <i style="--h: 42%"></i>
        <i style="--h: 76%"></i>
        <i style="--h: 52%"></i>
        <i style="--h: 66%"></i>
        <i style="--h: 48%"></i>
      </div>
      <div class="mira-visual__chips">
        <span>stage.changed</span>
        <span>turn.evaluated</span>
        <span>context.built</span>
      </div>
    </div>

    <div class="mira-visual__panel mira-visual__panel--score">
      <div class="mira-visual__ring">
        <span>86</span>
      </div>
      <div>
        <p>Fit score</p>
        <strong>Strong match</strong>
      </div>
    </div>

    <div class="mira-visual__panel mira-visual__panel--stack">
      <div class="mira-visual__asset">JD</div>
      <div class="mira-visual__asset">CV</div>
      <div class="mira-visual__asset">Git</div>
      <div class="mira-visual__asset">Video</div>
    </div>

    <div class="mira-visual__panel mira-visual__panel--call">
      <span class="mira-visual__camera"></span>
      <div>
        <p>Realtime interview</p>
        <strong>Voice + video</strong>
      </div>
    </div>
  </div>
</template>

<style scoped>
.mira-visual {
  position: relative;
  width: min(100%, 520px);
  aspect-ratio: 1.05;
  isolation: isolate;
}

.mira-visual__grid {
  position: absolute;
  inset: 4%;
  border-radius: 28px;
  background:
    linear-gradient(rgba(45, 42, 38, 0.06) 1px, transparent 1px),
    linear-gradient(90deg, rgba(45, 42, 38, 0.06) 1px, transparent 1px),
    linear-gradient(135deg, rgba(255, 255, 255, 0.9), rgba(248, 245, 240, 0.72));
  background-size: 34px 34px, 34px 34px, auto;
  border: 1px solid var(--color-border-light);
  box-shadow: var(--shadow-xl);
}

.mira-visual__panel {
  position: absolute;
  background: rgba(255, 255, 255, 0.92);
  border: 1px solid rgba(229, 224, 216, 0.9);
  border-radius: 18px;
  box-shadow: 0 18px 48px rgba(45, 42, 38, 0.12);
  backdrop-filter: blur(16px);
}

.mira-visual__panel--main {
  left: 8%;
  top: 12%;
  width: 70%;
  min-height: 54%;
  padding: 20px;
}

.mira-visual__panel-head {
  display: flex;
  align-items: center;
  gap: 7px;
  color: var(--color-ink-muted);
  font-size: 11px;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.mira-visual__panel-head span {
  width: 8px;
  height: 8px;
  border-radius: 999px;
  background: var(--color-accent);
}

.mira-visual__panel-head span:nth-child(2) {
  background: var(--color-secondary);
}

.mira-visual__panel-head span:nth-child(3) {
  background: var(--color-primary);
}

.mira-visual__panel-head strong {
  margin-left: auto;
  font-weight: 700;
}

.mira-visual__stage {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  margin-top: 26px;
}

.mira-visual__stage p,
.mira-visual__score p,
.mira-visual__call p {
  margin: 0 0 4px;
  color: var(--color-ink-muted);
  font-size: 12px;
}

.mira-visual__stage h3 {
  margin: 0;
  max-width: 220px;
  font-size: 24px;
}

.mira-visual__stage span {
  align-self: flex-start;
  padding: 5px 9px;
  border-radius: 999px;
  background: rgba(168, 181, 160, 0.16);
  color: #63745b;
  font-size: 11px;
  font-weight: 800;
}

.mira-visual__timeline {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  align-items: end;
  gap: 8px;
  height: 94px;
  margin-top: 24px;
  padding: 12px;
  border-radius: 14px;
  background: var(--color-surface);
}

.mira-visual__timeline i {
  display: block;
  height: var(--h);
  border-radius: 8px 8px 3px 3px;
  background: linear-gradient(180deg, var(--color-primary-light), var(--color-primary));
}

.mira-visual__chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 16px;
}

.mira-visual__chips span {
  padding: 6px 9px;
  border-radius: 999px;
  background: rgba(196, 149, 106, 0.1);
  color: var(--color-primary-dark);
  font-size: 11px;
  font-weight: 700;
}

.mira-visual__panel--score {
  right: 4%;
  top: 7%;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px;
}

.mira-visual__ring {
  width: 54px;
  height: 54px;
  border-radius: 999px;
  background:
    radial-gradient(circle at center, white 56%, transparent 58%),
    conic-gradient(var(--color-secondary) 0 86%, var(--color-border-light) 86% 100%);
  display: grid;
  place-items: center;
  color: var(--color-ink);
  font-weight: 800;
}

.mira-visual__panel--score strong,
.mira-visual__panel--call strong {
  color: var(--color-ink);
  font-size: 13px;
}

.mira-visual__panel--stack {
  right: 8%;
  bottom: 14%;
  display: grid;
  grid-template-columns: repeat(2, 64px);
  gap: 10px;
  padding: 12px;
}

.mira-visual__asset {
  display: grid;
  place-items: center;
  height: 52px;
  border-radius: 14px;
  background: var(--color-surface);
  color: var(--color-ink-light);
  font-size: 12px;
  font-weight: 800;
}

.mira-visual__panel--call {
  left: 16%;
  bottom: 7%;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 13px 15px;
}

.mira-visual__camera {
  width: 46px;
  height: 32px;
  border-radius: 10px;
  background: var(--color-ink);
  position: relative;
}

.mira-visual__camera::after {
  content: "";
  position: absolute;
  right: -12px;
  top: 8px;
  border-left: 14px solid var(--color-ink);
  border-top: 8px solid transparent;
  border-bottom: 8px solid transparent;
}

@media (max-width: 640px) {
  .mira-visual {
    max-width: 360px;
  }

  .mira-visual__panel--main {
    width: 78%;
    padding: 16px;
  }

  .mira-visual__stage h3 {
    font-size: 19px;
  }

  .mira-visual__panel--stack {
    grid-template-columns: repeat(2, 52px);
  }

  .mira-visual__asset {
    height: 42px;
  }
}
</style>
