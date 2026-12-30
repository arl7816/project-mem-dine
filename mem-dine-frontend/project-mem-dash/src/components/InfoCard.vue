<script setup lang="ts">
import type { basicRecipeInformation } from '@/types/recipe'

defineProps<{
    recipe: basicRecipeInformation
}>()

const emit = defineEmits<{
    select: [recipe: basicRecipeInformation]
}>()
</script>

<template>
    <button class="card" type="button" @click="emit('select', recipe)">
        <span class="card-image" aria-hidden="true">
            <span>Image placeholder</span>
        </span>
        <span class="card-title">{{ recipe.name }}</span>
    </button>
</template>

<style scoped>
.card {
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
    width: 100%;
    max-width: 10rem;
    justify-self: start;
    aspect-ratio: 1;
    padding: 0.75rem;
    border: 1.5px solid var(--color-black);
    border-radius: 5px;
    background: var(--color-white);
    color: var(--color-black);
    text-align: center;
    cursor: pointer;
    transition:
        transform 180ms ease,
        box-shadow 180ms ease;
}

.card:hover,
.card:focus-visible {
    z-index: 1;
    transform: translateY(-2px);
    box-shadow: 0 5px 14px rgb(0 23 54 / 14%);
}

.card-image {
    display: grid;
    flex: 1;
    min-height: 0;
    width: 100%;
    place-items: center;
    border-radius: 3px;
    background: #f0f2f4;
    color: #5b6570;
    font-size: 0.875rem;
}

.card-title {
    font-size: 1rem;
    font-weight: 500;
}

@media (prefers-reduced-motion: reduce) {
    .card {
        transition-duration: 0.01ms;
    }
}
</style>
