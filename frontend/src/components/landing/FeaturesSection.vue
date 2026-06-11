<script setup>
import { useRouter } from 'vue-router'
import MiraFeatureIcon from '@/components/common/MiraFeatureIcon.vue'

const router = useRouter()

const features = [
  {
    title: 'AI 模拟面试 Agent',
    desc: '基于简历、JD、GitHub 项目和历史记忆推进面试，按阶段追问并记录面试信号。',
    tag: '阶段事件 + 动态追问',
    route: '/interview',
    icon: 'interview',
    color: '#C4956A',
    bg: 'linear-gradient(135deg, rgba(196,149,106,0.16), rgba(196,149,106,0.06))',
  },
  {
    title: 'GitHub 源码分析',
    desc: '分析代码结构、技术栈和项目亮点，让技术追问围绕真实项目展开。',
    tag: '代码理解 + 项目深挖',
    route: '/analysis/github',
    icon: 'github',
    color: '#6F8A66',
    bg: 'linear-gradient(135deg, rgba(168,181,160,0.22), rgba(168,181,160,0.08))',
  },
  {
    title: '结构化面试报告',
    desc: '生成总分、维度评分、阶段反馈、追问链路、风险信号和下一步训练计划。',
    tag: '评分 + 复盘 + 记忆',
    route: '/interview',
    icon: 'report',
    color: '#E8937A',
    bg: 'linear-gradient(135deg, rgba(232,147,122,0.18), rgba(232,147,122,0.06))',
  },
  {
    title: 'JD 与简历上下文',
    desc: '岗位要求和候选人经历会作为稳定上下文进入面试，而不是只做一次性分析。',
    tag: '岗位匹配',
    route: '/analysis/jd',
    icon: 'jd',
    color: '#8B6F47',
    bg: 'linear-gradient(135deg, rgba(139,111,71,0.16), rgba(139,111,71,0.05))',
  },
  {
    title: '语音与视频面试',
    desc: '语音实时对话可升级为视频面试，摄像头观察会进入最终反馈。',
    tag: 'Realtime + Video',
    route: '/interview',
    icon: 'video',
    color: '#527C83',
    bg: 'linear-gradient(135deg, rgba(82,124,131,0.18), rgba(82,124,131,0.06))',
  },
  {
    title: '长会话与记忆',
    desc: '长会话会压缩上下文，重要候选人信号会沉淀为后续训练记忆。',
    tag: 'Context + Memory',
    route: '/interview',
    icon: 'memory',
    color: '#7B6AA8',
    bg: 'linear-gradient(135deg, rgba(123,106,168,0.16), rgba(123,106,168,0.05))',
  },
]
</script>

<template>
  <section id="features" class="features-section">
    <div class="container">
      <div class="text-center mb-16 reveal">
        <div class="features-section__eyebrow">
          <MiraFeatureIcon type="runtime" :size="16" stroke="currentColor" />
          Agent 能力
        </div>
        <h2 class="features-section__title">从追问到复盘，完整闭环</h2>
        <p class="features-section__subtitle">
          Mira 不只是问答机器人，而是围绕一次模拟面试运行的 agent harness。
        </p>
      </div>

      <div class="features-section__grid">
        <button
          v-for="(f, i) in features"
          :key="f.title"
          type="button"
          class="features-section__card reveal"
          :style="{ transitionDelay: `${i * 0.06}s` }"
          @click="router.push(f.route)"
        >
          <span class="features-section__icon" :style="{ background: f.bg, color: f.color }">
            <MiraFeatureIcon :type="f.icon" :size="32" stroke="currentColor" />
          </span>
          <span class="features-section__copy">
            <strong>{{ f.title }}</strong>
            <span>{{ f.desc }}</span>
          </span>
          <span class="features-section__tag">{{ f.tag }}</span>
        </button>
      </div>
    </div>
  </section>
</template>

<style scoped>
.features-section {
  padding: 6rem 0;
  background: var(--color-surface);
}

.features-section__eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
  color: var(--color-primary);
  font-size: var(--text-xs);
  font-weight: var(--weight-bold);
  letter-spacing: 0.1em;
  text-transform: uppercase;
}

.features-section__title {
  margin-bottom: 1rem;
  font-family: var(--font-heading);
  font-size: clamp(2rem, 4vw, 3rem);
  letter-spacing: 0;
}

.features-section__subtitle {
  max-width: 580px;
  margin: 0 auto;
  color: var(--color-ink-light);
  font-size: var(--text-lg);
  line-height: var(--leading-relaxed);
}

.features-section__grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1rem;
}

.features-section__card {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 1rem;
  min-height: 188px;
  padding: 1.35rem;
  text-align: left;
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-xl);
  background: var(--color-white);
  transition:
    transform var(--duration-normal) var(--ease-out),
    border-color var(--duration-normal) var(--ease-out),
    box-shadow var(--duration-normal) var(--ease-out);
}

.features-section__card:hover {
  transform: translateY(-5px);
  border-color: var(--color-primary-light);
  box-shadow: var(--shadow-lg);
}

.features-section__icon {
  display: grid;
  place-items: center;
  width: 64px;
  height: 64px;
  border-radius: 16px;
}

.features-section__copy {
  min-width: 0;
}

.features-section__copy strong {
  display: block;
  margin-bottom: 0.6rem;
  color: var(--color-ink);
  font-family: var(--font-heading);
  font-size: var(--text-xl);
  line-height: var(--leading-tight);
}

.features-section__copy span {
  display: block;
  color: var(--color-ink-light);
  font-size: var(--text-sm);
  line-height: var(--leading-relaxed);
}

.features-section__tag {
  grid-column: 1 / -1;
  align-self: end;
  justify-self: start;
  padding: 0.3rem 0.75rem;
  border-radius: var(--radius-full);
  background: var(--color-surface);
  color: var(--color-ink-muted);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
}

@media (max-width: 980px) {
  .features-section__grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .features-section {
    padding: 4rem 0;
  }

  .features-section__grid {
    grid-template-columns: 1fr;
  }

  .features-section__card {
    min-height: 0;
  }
}
</style>
