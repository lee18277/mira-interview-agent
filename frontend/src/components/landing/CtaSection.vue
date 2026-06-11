<script setup>
import MiraFeatureIcon from '@/components/common/MiraFeatureIcon.vue'

const steps = [
  { label: 'JD', icon: 'jd' },
  { label: 'Resume', icon: 'resume' },
  { label: 'Interview', icon: 'video' },
  { label: 'Report', icon: 'report' },
]
</script>

<template>
  <section class="cta-section">
    <div class="container">
      <div class="cta-section__inner reveal">
        <div class="cta-section__flow" aria-hidden="true">
          <span
            v-for="step in steps"
            :key="step.label"
            class="cta-section__step"
          >
            <MiraFeatureIcon :type="step.icon" :size="24" stroke="currentColor" />
            <small>{{ step.label }}</small>
          </span>
        </div>

        <h2>准备好开始了吗？</h2>
        <p>
          先把 JD、简历和项目上下文放进来，再进入一场可复盘的模拟面试。
        </p>
        <router-link
          to="/interview"
          class="btn btn--primary no-underline inline-flex"
        >
          立即开始
        </router-link>
      </div>
    </div>
  </section>
</template>

<style scoped>
.cta-section {
  padding: 5rem 0;
}

.cta-section__inner {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.cta-section__flow {
  display: inline-flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.75rem;
  margin-bottom: 2rem;
  padding: 0.7rem;
  border: 1px solid var(--color-border-light);
  border-radius: 22px;
  background: var(--color-white);
  box-shadow: var(--shadow-md);
}

.cta-section__step {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  min-height: 48px;
  padding: 0.6rem 0.9rem;
  border-radius: 16px;
  background: var(--color-surface);
  color: var(--color-primary-dark);
  font-weight: var(--weight-bold);
}

.cta-section__step small {
  color: var(--color-ink-light);
  font-size: var(--text-xs);
}

.cta-section h2 {
  margin-bottom: 1rem;
  font-size: clamp(2rem, 4vw, 3rem);
}

.cta-section p {
  max-width: 560px;
  margin: 0 auto 2rem;
  color: var(--color-ink-light);
  font-size: var(--text-lg);
  line-height: var(--leading-relaxed);
}

.cta-section .btn {
  padding: 1rem 2.5rem;
  font-size: var(--text-lg);
}
</style>
