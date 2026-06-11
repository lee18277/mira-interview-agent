<script setup>
const props = defineProps({
  type: { type: String, default: 'interview' },
  size: { type: Number, default: 32 },
  stroke: { type: String, default: 'currentColor' },
})
</script>

<template>
  <svg
    :width="props.size"
    :height="props.size"
    viewBox="0 0 32 32"
    fill="none"
    aria-hidden="true"
  >
    <g
      :stroke="props.stroke"
      stroke-width="2"
      stroke-linecap="round"
      stroke-linejoin="round"
    >
      <template v-if="type === 'github'">
        <path d="M9 11l-4 5 4 5" />
        <path d="M23 11l4 5-4 5" />
        <path d="M18 8l-4 16" />
        <path d="M8 26h16" opacity=".45" />
      </template>

      <template v-else-if="type === 'report'">
        <rect x="7" y="4" width="18" height="24" rx="3" />
        <path d="M11 11h10" />
        <path d="M11 16h6" />
        <path d="M11 21h8" />
        <path d="M22 20l2 2 4-5" />
      </template>

      <template v-else-if="type === 'jd'">
        <rect x="7" y="5" width="18" height="22" rx="3" />
        <path d="M11 11h10" />
        <path d="M11 15h7" />
        <path d="M11 20h4" />
        <path d="M19 20h4" />
      </template>

      <template v-else-if="type === 'resume'">
        <path d="M10 5h9l5 5v17H10z" />
        <path d="M19 5v6h5" />
        <circle cx="16" cy="15" r="2.5" />
        <path d="M12 23c1.5-3 6.5-3 8 0" />
      </template>

      <template v-else-if="type === 'video'">
        <rect x="5" y="9" width="16" height="14" rx="3" />
        <path d="M21 14l6-4v12l-6-4" />
        <path d="M10 26h7" opacity=".45" />
      </template>

      <template v-else-if="type === 'memory'">
        <path d="M9 8a7 7 0 0114 0v12a5 5 0 01-5 5h-5a5 5 0 01-5-5V8z" />
        <path d="M12 12h8" />
        <path d="M12 17h6" />
        <path d="M16 4v4" opacity=".45" />
      </template>

      <template v-else-if="type === 'runtime'">
        <path d="M6 16h5l3-7 4 14 3-7h5" />
        <path d="M7 26h18" opacity=".45" />
        <path d="M7 6h18" opacity=".45" />
      </template>

      <template v-else>
        <circle cx="16" cy="16" r="9" />
        <path d="M16 9v7l5 3" />
        <path d="M8 25l4-3" opacity=".45" />
        <path d="M24 25l-4-3" opacity=".45" />
      </template>
    </g>
  </svg>
</template>
