<script setup>
import { computed, onMounted, ref } from 'vue'
import AnalysisLayout from '@/layouts/AnalysisLayout.vue'
import SectionCard from '@/components/common/SectionCard.vue'
import { api } from '@/api/index.js'

const jdInput = ref('')
const loading = ref(false)
const loadingJds = ref(false)
const deletingId = ref(null)
const results = ref(null)
const error = ref(null)
const savedJds = ref([])
const currentStep = ref(-1)
const processLog = ref([])
let stepTimer = null

const analysisSteps = [
  { title: '读取 JD 内容', desc: '校验文本长度，提取岗位标题和原始描述' },
  { title: '调用 JD 分析 Agent', desc: '结合 jd-analyzer prompt 拆解岗位要求' },
  { title: '结构化分析结果', desc: '解析模型输出为要求、隐含期望、风险和建议' },
  { title: '保存为面试上下文', desc: '写入数据库，后续面试可选择并注入 agent' },
]

const selectedJdId = computed(() => results.value?.id || null)
const visibleJds = computed(() => savedJds.value.slice(0, 12))

function resultFromSavedJd(jd) {
  return {
    id: jd.id,
    user_id: jd.user_id,
    title: jd.title,
    content: jd.content,
    created_at: jd.created_at,
    updated_at: jd.updated_at,
    ...(jd.analysis_result || {}),
  }
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function stopProcess(reset = true) {
  if (stepTimer) {
    window.clearInterval(stepTimer)
    stepTimer = null
  }
  if (reset) {
    currentStep.value = -1
    processLog.value = []
  }
}

function startProcess() {
  stopProcess()
  currentStep.value = 0
  processLog.value = [{ text: analysisSteps[0].desc, status: 'running' }]
  let index = 1
  stepTimer = window.setInterval(() => {
    if (index >= analysisSteps.length) {
      stopProcess(false)
      return
    }
    currentStep.value = index
    processLog.value.push({ text: analysisSteps[index].desc, status: 'running' })
    index += 1
  }, 900)
}

function finishProcess(success = true) {
  stopProcess(false)
  currentStep.value = success ? analysisSteps.length : -1
  processLog.value = processLog.value.map((item) => ({ ...item, status: 'done' }))
  processLog.value.push({
    text: success ? '分析完成，已保存到 JD 历史。' : '分析失败，请检查模型配置或稍后重试。',
    status: success ? 'done' : 'error',
  })
}

async function loadSavedJds() {
  loadingJds.value = true
  try {
    savedJds.value = await api.getJds()
  } catch (e) {
    console.error('Failed to load saved JDs:', e)
  } finally {
    loadingJds.value = false
  }
}

async function analyze() {
  if (!jdInput.value.trim()) return
  loading.value = true
  error.value = null
  startProcess()
  try {
    results.value = await api.analyzeJd(jdInput.value)
    finishProcess(true)
    await loadSavedJds()
  } catch (e) {
    finishProcess(false)
    error.value = e.message || '分析失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

function newAnalysis() {
  results.value = null
  error.value = null
  jdInput.value = ''
  stopProcess()
}

function selectSavedJd(jd) {
  results.value = resultFromSavedJd(jd)
  jdInput.value = jd.content || ''
  error.value = null
  stopProcess()
}

async function deleteSavedJd(jd) {
  if (!window.confirm(`删除「${jd.title || '未命名 JD'}」？`)) return
  deletingId.value = jd.id
  try {
    await api.deleteJd(jd.id)
    savedJds.value = savedJds.value.filter((item) => item.id !== jd.id)
    if (selectedJdId.value === jd.id) {
      newAnalysis()
    }
  } catch (e) {
    error.value = e.message || '删除失败，请稍后重试'
  } finally {
    deletingId.value = null
  }
}

onMounted(loadSavedJds)
</script>

<template>
  <AnalysisLayout>
    <div class="grid gap-6 lg:grid-cols-[300px_minmax(0,1fr)]">
      <aside class="bg-white dark:bg-surface border border-border-light dark:border-border rounded-xl p-5 h-fit">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h3 class="text-base font-semibold text-ink">JD 历史</h3>
            <p class="text-xs text-ink-muted mt-1">用于后续模拟面试选择</p>
          </div>
          <button class="text-xs text-primary hover:underline" @click="newAnalysis">新建</button>
        </div>

        <div v-if="loadingJds" class="py-8 text-center text-sm text-ink-muted">加载中...</div>
        <div v-else-if="visibleJds.length" class="space-y-2 max-h-[560px] overflow-y-auto pr-1">
          <div
            v-for="jd in visibleJds"
            :key="jd.id"
            class="group rounded-lg border p-3 transition-colors"
            :class="selectedJdId === jd.id ? 'border-primary bg-primary/5' : 'border-border-light dark:border-border hover:border-primary/50'"
          >
            <div class="block w-full text-left">
              <span class="block text-sm font-medium text-ink truncate">{{ jd.title || '未命名 JD' }}</span>
              <span class="block text-xs text-ink-muted mt-1">{{ formatDate(jd.updated_at || jd.created_at) }}</span>
            </div>
            <div class="flex items-center justify-between mt-3">
              <span class="text-xs text-ink-muted">{{ jd.content?.length || 0 }} 字</span>
              <div class="flex items-center gap-3">
                <button
                  class="text-xs text-primary hover:underline"
                  @click="selectSavedJd(jd)"
                >
                  查看结果
                </button>
                <button
                  class="text-xs text-red-500 opacity-80 hover:opacity-100 disabled:opacity-40"
                  :disabled="deletingId === jd.id"
                  @click.stop="deleteSavedJd(jd)"
                >
                  {{ deletingId === jd.id ? '删除中' : '删除' }}
                </button>
              </div>
            </div>
          </div>
        </div>
        <div v-else class="py-8 text-center">
          <p class="text-sm text-ink-muted">暂无 JD</p>
          <button class="mt-2 text-sm text-primary hover:underline" @click="newAnalysis">粘贴一个 JD</button>
        </div>
      </aside>

      <main class="min-w-0 space-y-6">
        <div v-if="!results" class="bg-white dark:bg-surface border border-border-light dark:border-border rounded-xl p-6">
          <div class="flex items-center gap-3 mb-5">
            <div class="w-11 h-11 rounded-lg bg-moss-green/15 flex items-center justify-center shrink-0">
              <svg width="22" height="22" viewBox="0 0 22 22" fill="none">
                <rect x="4" y="3" width="14" height="16" rx="2" stroke="currentColor" stroke-width="1.8"/>
                <line x1="7" y1="7" x2="15" y2="7" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/>
                <line x1="7" y1="10.5" x2="13" y2="10.5" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/>
                <line x1="7" y1="14" x2="14" y2="14" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/>
              </svg>
            </div>
            <div>
              <h2 class="text-xl font-bold text-ink">粘贴职位描述 (JD)</h2>
              <p class="text-sm text-ink-muted">拆解岗位要求，并保存为后续面试上下文</p>
            </div>
          </div>

          <textarea
            v-model="jdInput"
            class="w-full min-h-[260px] px-5 py-4 bg-surface dark:bg-surface-alt border border-border-light dark:border-border rounded-lg text-sm font-mono text-ink outline-none focus:border-primary focus:shadow-glow resize-y transition-theme placeholder:text-ink-muted placeholder:font-sans"
            placeholder="将 JD 内容粘贴到这里..."
          ></textarea>

          <div v-if="error" class="mt-3 px-4 py-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg text-sm text-red-600 dark:text-red-400">
            {{ error }}
          </div>

          <div class="flex items-center justify-between mt-5 gap-4">
            <span class="text-xs text-ink-muted">建议粘贴完整职位描述，包括职责、要求、加分项和团队信息。</span>
            <button class="btn btn--primary shrink-0" :disabled="!jdInput.trim() || loading" @click="analyze">
              {{ loading ? '分析中...' : '开始分析' }}
            </button>
          </div>
        </div>

        <div v-if="loading || processLog.length" class="bg-white dark:bg-surface border border-border-light dark:border-border rounded-xl p-5">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-base font-semibold text-ink">分析过程</h3>
            <span class="text-xs text-ink-muted">{{ loading ? '进行中' : '已完成' }}</span>
          </div>
          <div class="grid gap-3 md:grid-cols-4">
            <div
              v-for="(step, index) in analysisSteps"
              :key="step.title"
              class="rounded-lg border p-3"
              :class="index < currentStep ? 'border-primary bg-primary/5' : index === currentStep ? 'border-primary text-primary' : 'border-border-light dark:border-border text-ink-muted'"
            >
              <div class="text-xs mb-1">Step {{ index + 1 }}</div>
              <div class="text-sm font-medium">{{ step.title }}</div>
            </div>
          </div>
          <ul class="mt-4 space-y-2 text-sm">
            <li v-for="(item, index) in processLog" :key="index" class="flex items-start gap-2 text-ink-light">
              <span
                class="mt-1 h-2 w-2 rounded-full shrink-0"
                :class="item.status === 'error' ? 'bg-red-500' : item.status === 'done' ? 'bg-primary' : 'bg-amber-400'"
              ></span>
              <span>{{ item.text }}</span>
            </li>
          </ul>
        </div>

        <div v-if="results" class="space-y-5 animate-fade-in">
          <div class="flex items-center justify-between gap-4">
            <div>
              <h2 class="text-xl font-bold text-ink">JD 分析报告</h2>
              <p class="text-sm text-ink-muted mt-1">{{ results.title || '未命名 JD' }}</p>
            </div>
            <div class="flex items-center gap-2">
              <button class="btn btn--secondary" @click="newAnalysis">重新分析</button>
              <button
                v-if="selectedJdId"
                class="px-4 py-2 rounded-lg border border-red-200 text-sm text-red-500 hover:bg-red-50"
                :disabled="deletingId === selectedJdId"
                @click="deleteSavedJd(results)"
              >
                删除
              </button>
            </div>
          </div>

          <details class="bg-white dark:bg-surface border border-border-light dark:border-border rounded-xl p-5">
            <summary class="cursor-pointer text-sm font-semibold text-ink">查看 JD 原文</summary>
            <pre class="mt-4 whitespace-pre-wrap text-sm leading-relaxed text-ink-light bg-surface dark:bg-surface-alt rounded-lg p-4 max-h-[320px] overflow-auto">{{ results.content }}</pre>
          </details>

          <SectionCard icon="list" title="核心要求拆解">
            <ul class="space-y-3 text-sm text-ink-light">
              <li v-for="(r, i) in (results.requirements || [])" :key="i" class="flex gap-3">
                <span
                  class="px-2 py-0.5 text-xs font-medium rounded-full h-fit shrink-0"
                  :class="r.type === '硬性要求' ? 'bg-coral-sand/10 text-coral-sand' : 'bg-moss-green/10 text-moss-green'"
                >{{ r.type }}</span>
                <span class="text-ink">{{ r.text }}</span>
              </li>
            </ul>
          </SectionCard>

          <SectionCard icon="info" title="隐含期望分析">
            <ul class="space-y-2 text-sm text-ink-light">
              <li v-for="(item, i) in (results.implicit_expectations || [])" :key="i">
                {{ item.text }}
              </li>
            </ul>
          </SectionCard>

          <SectionCard icon="warning" title="雷点预警">
            <ul class="space-y-3 text-sm text-ink-light">
              <li v-for="(flag, i) in (results.red_flags || [])" :key="i" class="flex items-start gap-2">
                <span
                  class="px-2 py-0.5 text-xs font-medium rounded-full shrink-0"
                  :class="{
                    'bg-red-100 text-red-600': flag.severity === '高',
                    'bg-amber-100 text-amber-600': flag.severity === '中',
                    'bg-gray-100 text-gray-600': flag.severity === '低',
                  }"
                >{{ flag.severity }}风险</span>
                <span class="text-ink">{{ flag.text }}</span>
              </li>
            </ul>
          </SectionCard>

          <SectionCard icon="plus" title="针对性准备建议">
            <ul class="space-y-2 text-sm text-ink-light">
              <li v-for="(s, i) in (results.suggestions || [])" :key="i">{{ s }}</li>
            </ul>
          </SectionCard>
        </div>
      </main>
    </div>
  </AnalysisLayout>
</template>
