<script setup>
import MiraProductVisual from '@/components/common/MiraProductVisual.vue'
</script>

<template>
  <section class="hero-section">
    <div class="container hero-section__inner">
      <div class="hero-section__content text-center lg:text-left">
        <div class="hero-section__badge animate-hero-fade-up" style="animation-delay: 0.1s">
          <span></span>
          AI 模拟面试 Agent
        </div>

        <h1
          class="hero-section__title animate-hero-fade-up"
          style="animation-delay: 0.2s"
        >
          像真实面试一样<br>
          <span>练到有把握</span>
        </h1>

        <p
          class="hero-section__desc animate-hero-fade-up"
          style="animation-delay: 0.35s"
        >
          Mira 会读取简历、JD 和 GitHub 项目，按面试阶段动态追问，并在结束后生成可复盘的结构化报告。
        </p>

        <div class="hero-section__actions animate-hero-fade-up" style="animation-delay: 0.5s">
          <router-link to="/interview" class="btn btn--primary no-underline">
            <svg class="btn__icon" viewBox="0 0 18 18" fill="none">
              <path d="M4 9h10M10 5l4 4-4 4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
            开始模拟面试
          </router-link>
          <router-link to="/analysis/jd" class="btn btn--secondary no-underline">
            分析岗位 JD
          </router-link>
        </div>
      </div>

      <div class="hero-section__visual animate-hero-fade-scale" style="animation-delay: 0.3s">
        <MiraProductVisual />
      </div>
    </div>
  </section>
</template>

<style scoped>
.hero-section {
  position: relative;
  overflow: hidden;
  padding-top: calc(var(--nav-height) + 4.5rem);
  padding-bottom: 5rem;
}

.hero-section::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  background:
    linear-gradient(115deg, rgba(196, 149, 106, 0.09), transparent 34%),
    linear-gradient(245deg, rgba(168, 181, 160, 0.16), transparent 36%),
    var(--color-base);
}

.hero-section__inner {
  display: grid;
  grid-template-columns: minmax(0, 0.96fr) minmax(360px, 1.04fr);
  align-items: center;
  gap: clamp(2rem, 5vw, 4rem);
}

.hero-section__badge {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.35rem 0.9rem;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-full);
  background: rgba(255, 255, 255, 0.68);
  color: var(--color-ink-muted);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
}

.hero-section__badge span {
  width: 7px;
  height: 7px;
  border-radius: 999px;
  background: var(--color-secondary);
}

.hero-section__title {
  margin: 1.5rem 0;
  font-family: var(--font-heading);
  font-size: var(--text-hero);
  font-weight: var(--weight-bold);
  line-height: 1.08;
  letter-spacing: 0;
}

.hero-section__title span {
  color: var(--color-primary);
}

.hero-section__desc {
  max-width: 510px;
  margin: 0 auto 2rem;
  color: var(--color-ink-light);
  font-size: var(--text-lg);
  line-height: var(--leading-relaxed);
}

.hero-section__actions {
  display: flex;
  justify-content: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.hero-section__visual {
  display: flex;
  justify-content: center;
  min-width: 0;
}

@media (min-width: 1024px) {
  .hero-section__desc {
    margin-left: 0;
  }

  .hero-section__actions {
    justify-content: flex-start;
  }
}

@media (max-width: 900px) {
  .hero-section {
    padding-top: calc(var(--nav-height) + 3rem);
  }

  .hero-section__inner {
    grid-template-columns: 1fr;
  }
}
</style>
