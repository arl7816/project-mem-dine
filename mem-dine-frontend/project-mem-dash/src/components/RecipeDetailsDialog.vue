<script setup lang="ts">
import { onBeforeUnmount, ref, watch } from 'vue'
import { recipeService } from '../../api/services/recipeService'
import type { basicRecipeInformation, fullRecipeInformation } from '@/types/recipe'

const props = defineProps<{
    recipe: basicRecipeInformation | null
}>()

const emit = defineEmits<{
    close: []
    deleted: [id: number]
}>()

const imagePlaceholders = ['Image placeholder 1', 'Image placeholder 2']
const ingredients = [
    { name: 'Main ingredient', quantity: '1 cup' },
    { name: 'Supporting ingredient', quantity: '1/2 cup' },
    { name: 'Seasoning', quantity: 'To taste' },
]
const instructions = [
    'Prepare and measure the ingredients.',
    'Combine the ingredients and cook as directed.',
    'Plate and serve.',
]
const detailsDialog = ref<HTMLDialogElement | null>(null)
const currentImageIndex = ref(0)
const deleteHoldProgress = ref(0)
const recipeDetails = ref<fullRecipeInformation | null>(null)
const detailsLoading = ref(false)
const detailsLoadError = ref('')
const deleteLoading = ref(false)
const deleteError = ref('')
const deleteHoldDuration = 1800
let deleteHoldStartedAt: number | null = null
let deleteHoldFrame: number | null = null
let detailsRequestId = 0

watch(
    () => props.recipe,
    (recipe) => {
        if (recipe) {
            currentImageIndex.value = 0
            deleteError.value = ''
            if (!detailsDialog.value?.open) {
                detailsDialog.value?.showModal()
            }
            void loadRecipeDetails(recipe.id)
            return
        }

        detailsRequestId++
        recipeDetails.value = null
        detailsLoading.value = false
        detailsLoadError.value = ''
        if (detailsDialog.value?.open) {
            detailsDialog.value.close()
        }
    },
)

async function loadRecipeDetails(id: number) {
    const requestId = ++detailsRequestId
    detailsLoading.value = true
    detailsLoadError.value = ''
    recipeDetails.value = null

    try {
        const response = await recipeService.getRecipe(id)
        if (requestId !== detailsRequestId) {
            return
        }
        if (response.status !== 'success') {
            console.error('Failed to load recipe details:', response)
            detailsLoadError.value = 'Unable to load recipe details.'
            return
        }

        recipeDetails.value = response.data
    } catch (error) {
        if (requestId !== detailsRequestId) {
            return
        }
        console.error('Failed to load recipe details:', error)
        detailsLoadError.value = 'Unable to load recipe details.'
    } finally {
        if (requestId === detailsRequestId) {
            detailsLoading.value = false
        }
    }
}

function showPreviousImage() {
    currentImageIndex.value =
        (currentImageIndex.value - 1 + imagePlaceholders.length) % imagePlaceholders.length
}

function showNextImage() {
    currentImageIndex.value = (currentImageIndex.value + 1) % imagePlaceholders.length
}

function startDeleteHold() {
    if (deleteHoldStartedAt !== null || !props.recipe || deleteLoading.value) {
        return
    }

    deleteError.value = ''
    deleteHoldStartedAt = performance.now()
    const updateProgress = (timestamp: number) => {
        if (deleteHoldStartedAt === null) {
            return
        }

        const elapsed = timestamp - deleteHoldStartedAt
        deleteHoldProgress.value = Math.min(elapsed / deleteHoldDuration, 1)

        if (elapsed >= deleteHoldDuration) {
            deleteHoldStartedAt = null
            deleteHoldFrame = null
            void hideRecipe()
            return
        }

        deleteHoldFrame = requestAnimationFrame(updateProgress)
    }

    deleteHoldFrame = requestAnimationFrame(updateProgress)
}

function cancelDeleteHold() {
    if (deleteHoldFrame !== null) {
        cancelAnimationFrame(deleteHoldFrame)
    }
    deleteHoldFrame = null
    deleteHoldStartedAt = null
    deleteHoldProgress.value = 0
}

async function hideRecipe() {
    const recipe = props.recipe
    if (!recipe || deleteLoading.value) {
        return
    }

    deleteLoading.value = true
    deleteError.value = ''

    try {
        const response = await recipeService.hideRecipe(recipe.id)
        if (response.status !== 'success' || !response.data.hidden) {
            console.error('Failed to hide recipe:', response)
            if (props.recipe?.id === recipe.id) {
                deleteError.value = 'Unable to delete recipe. Please try again.'
                deleteHoldProgress.value = 0
            }
            return
        }

        emit('deleted', response.data.id)
        if (props.recipe?.id === recipe.id) {
            detailsDialog.value?.close()
        }
    } catch (error) {
        console.error('Failed to hide recipe:', error)
        if (props.recipe?.id === recipe.id) {
            deleteError.value = 'Unable to delete recipe. Please try again.'
            deleteHoldProgress.value = 0
        }
    } finally {
        deleteLoading.value = false
    }
}

function closeDetails() {
    detailsDialog.value?.close()
}

function handleClose() {
    cancelDeleteHold()
    deleteError.value = ''
    detailsRequestId++
    recipeDetails.value = null
    detailsLoading.value = false
    detailsLoadError.value = ''
    emit('close')
}

onBeforeUnmount(cancelDeleteHold)
</script>

<template>
    <dialog
        ref="detailsDialog"
        class="details-dialog"
        aria-labelledby="details-title"
        @click.self="closeDetails"
        @close="handleClose"
    >
        <div class="dialog-heading">
            <div>
                <p class="dialog-eyebrow">Recipe details</p>
                <h2 id="details-title">{{ recipeDetails?.name ?? recipe?.name }}</h2>
            </div>
            <button class="close-button" type="button" aria-label="Close details" @click="closeDetails">
                &times;
            </button>
        </div>
        <div class="details-layout">
            <div class="image-gallery" role="group" aria-label="Recipe images">
                <button
                    class="gallery-nav"
                    type="button"
                    aria-label="Previous image"
                    @click="showPreviousImage"
                >
                    &lsaquo;
                </button>
                <div
                    class="image-placeholder"
                    role="img"
                    :aria-label="imagePlaceholders[currentImageIndex]"
                >
                    <svg viewBox="0 0 24 24" aria-hidden="true">
                        <rect x="3" y="4" width="18" height="16" rx="2" />
                        <circle cx="8.5" cy="9" r="1.5" />
                        <path d="m21 15-5-5L5 20" />
                    </svg>
                    {{ imagePlaceholders[currentImageIndex] }}
                </div>
                <button
                    class="gallery-nav"
                    type="button"
                    aria-label="Next image"
                    @click="showNextImage"
                >
                    &rsaquo;
                </button>
                <div class="gallery-footer" aria-live="polite">
                    <div class="gallery-dots" aria-hidden="true">
                        <span
                            v-for="(_, index) in imagePlaceholders"
                            :key="index"
                            class="gallery-dot"
                            :class="{ 'is-active': currentImageIndex === index }"
                        />
                    </div>
                    <span>{{ currentImageIndex + 1 }} / {{ imagePlaceholders.length }}</span>
                </div>
            </div>

            <div class="details-info">
                <div class="details-actions" role="group" aria-label="Recipe actions">
                    <button class="edit-button" type="button" :aria-label="`Edit ${recipe?.name}`">
                        <svg viewBox="0 0 24 24" aria-hidden="true">
                            <path d="M12 20h9M16.5 3.5a2.1 2.1 0 0 1 3 3L8 18l-4 1 1-4Z" />
                        </svg>
                    </button>
                    <div class="delete-control">
                        <button
                            class="delete-button"
                            :class="{
                                'is-holding': deleteHoldProgress > 0 && deleteHoldProgress < 1,
                                'is-complete': deleteHoldProgress >= 1
                            }"
                            :style="{ '--hold-progress': `${deleteHoldProgress * 360}deg` }"
                            type="button"
                            :aria-label="`Hold to delete ${recipe?.name}`"
                            :disabled="deleteLoading"
                            @pointerdown="startDeleteHold"
                            @pointerup="cancelDeleteHold"
                            @pointerleave="cancelDeleteHold"
                            @pointercancel="cancelDeleteHold"
                            @keydown.space.prevent="startDeleteHold"
                            @keyup.space.prevent="cancelDeleteHold"
                            @keydown.enter.prevent="startDeleteHold"
                            @keyup.enter.prevent="cancelDeleteHold"
                            @blur="cancelDeleteHold"
                        >
                            <svg viewBox="0 0 24 24" aria-hidden="true">
                                <path d="M4 7h16M10 11v6m4-6v6M5 7l1 14h12l1-14M9 7V4h6v3" />
                            </svg>
                        </button>
                        <span v-if="deleteLoading" class="delete-hint" role="status">Deleting...</span>
                        <span v-else class="delete-hint">Hold to delete</span>
                    </div>
                </div>
                <p v-if="deleteError" class="delete-error" role="alert">{{ deleteError }}</p>
                <section class="description" aria-labelledby="description-heading">
                    <h3 id="description-heading">Description</h3>
                    <p v-if="detailsLoading" role="status">Loading recipe details...</p>
                    <p v-else-if="detailsLoadError" role="alert">{{ detailsLoadError }}</p>
                    <p v-else>{{ recipeDetails?.description || 'No description available.' }}</p>
                </section>
                <section class="links" aria-labelledby="links-heading">
                    <h3 id="links-heading">Links</h3>
                    <a href="#link-1" @click.prevent>Link 1 <span aria-hidden="true">↗</span></a>
                    <a href="#link-2" @click.prevent>Link 2 <span aria-hidden="true">↗</span></a>
                </section>
            </div>
        </div>
        <div class="recipe-content">
            <section class="recipe-section" aria-labelledby="ingredients-heading">
                <div class="section-heading">
                    <div>
                        <p>What you’ll need</p>
                        <h3 id="ingredients-heading">Ingredients</h3>
                    </div>
                    <span class="section-count">{{ ingredients.length }} items</span>
                </div>
                <ul class="ingredient-list">
                    <li v-for="ingredient in ingredients" :key="ingredient.name">
                        <span>{{ ingredient.name }}</span>
                        <span class="ingredient-quantity">{{ ingredient.quantity }}</span>
                    </li>
                </ul>
            </section>

            <section class="recipe-section" aria-labelledby="instructions-heading">
                <div class="section-heading">
                    <div>
                        <p>How to make it</p>
                        <h3 id="instructions-heading">Instructions</h3>
                    </div>
                    <span class="section-count">{{ instructions.length }} steps</span>
                </div>
                <ol class="instruction-list">
                    <li v-for="(instruction, index) in instructions" :key="instruction">
                        <span class="step-number" aria-hidden="true">{{ index + 1 }}</span>
                        <p>{{ instruction }}</p>
                    </li>
                </ol>
            </section>
        </div>
    </dialog>
</template>

<style scoped>
.details-dialog {
    box-sizing: border-box;
    width: min(94vw, 58rem);
    max-width: none;
    padding: clamp(1.25rem, 3vw, 2rem);
    max-height: 90vh;
    overflow: auto;
    border: 1px solid #e5e7eb;
    border-radius: 1rem;
    background: var(--color-white);
    color: var(--color-black);
    box-shadow: 0 1.5rem 4rem rgb(15 23 42 / 20%);
}

.details-dialog::backdrop {
    background: rgb(15 23 42 / 50%);
    -webkit-backdrop-filter: blur(3px);
    backdrop-filter: blur(3px);
}

.dialog-heading {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1rem;
    margin-bottom: 1.5rem;
}

.dialog-eyebrow {
    margin: 0 0 0.35rem;
    color: #667085;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.close-button {
    display: grid;
    flex: 0 0 auto;
    width: 2.5rem;
    height: 2.5rem;
    place-items: center;
    border: 0;
    border-radius: 50%;
    background: #f2f4f7;
    color: #344054;
    font-size: 1.5rem;
    line-height: 1;
    cursor: pointer;
}

.close-button:hover {
    background: #e4e7ec;
}

.details-dialog h2 {
    margin: 0;
    font-size: clamp(1.35rem, 2.5vw, 1.75rem);
    font-weight: 600;
    line-height: 1.2;
}

.details-layout {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    align-items: start;
    gap: clamp(1.25rem, 3vw, 2rem);
}

.recipe-content {
    display: grid;
    grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr);
    gap: 1rem;
    margin-top: 1rem;
}

.recipe-section {
    min-width: 0;
    padding: 1.1rem;
    border: 1px solid #eaecf0;
    border-radius: 0.75rem;
    background: #fcfcfd;
}

.section-heading {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    margin-bottom: 0.75rem;
}

.section-heading p {
    margin: 0 0 0.2rem;
    color: #667085;
    font-size: 0.75rem;
}

.section-heading h3 {
    margin: 0;
    font-size: 1rem;
    font-weight: 600;
}

.section-count {
    flex: 0 0 auto;
    padding: 0.3rem 0.55rem;
    border-radius: 100px;
    background: #f2f4f7;
    color: #475467;
    font-size: 0.75rem;
}

.ingredient-list,
.instruction-list {
    margin: 0;
    padding: 0;
    list-style: none;
}

.ingredient-list li {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    padding: 0.7rem 0;
    border-bottom: 1px solid #eaecf0;
    color: #344054;
    font-size: 0.875rem;
}

.ingredient-list li:last-child {
    padding-bottom: 0;
    border-bottom: 0;
}

.ingredient-quantity {
    flex: 0 0 auto;
    color: #667085;
    font-size: 0.8rem;
}

.instruction-list {
    display: flex;
    flex-direction: column;
    gap: 0.85rem;
}

.instruction-list li {
    display: flex;
    align-items: flex-start;
    gap: 0.7rem;
}

.step-number {
    display: grid;
    flex: 0 0 auto;
    width: 1.5rem;
    height: 1.5rem;
    place-items: center;
    border-radius: 50%;
    background: #eef2f6;
    color: #344054;
    font-size: 0.75rem;
    font-weight: 600;
}

.instruction-list p {
    margin: 0;
    color: #475467;
    font-size: 0.875rem;
    line-height: 1.5;
}

.image-gallery {
    display: grid;
    grid-template-columns: 2.5rem minmax(0, 1fr) 2.5rem;
    align-items: center;
    gap: 0.5rem;
    padding: 0.75rem;
    border: 1px solid #eaecf0;
    border-radius: 0.875rem;
    background: #f9fafb;
}

.image-placeholder {
    box-sizing: border-box;
    display: grid;
    place-items: center;
    align-content: center;
    gap: 0.75rem;
    width: 100%;
    aspect-ratio: 4 / 3;
    justify-self: center;
    border: 1px dashed #cbd2d9;
    border-radius: 0.625rem;
    background: linear-gradient(145deg, #eef2f6, #e5eaf0);
    color: #667085;
    font-size: 0.875rem;
    text-align: center;
}

.image-placeholder svg {
    width: 2rem;
    height: 2rem;
    fill: none;
    stroke: #98a2b3;
    stroke-linecap: round;
    stroke-linejoin: round;
    stroke-width: 1.4;
}

.gallery-nav {
    width: 2.25rem;
    height: 2.25rem;
    border: 1px solid #e4e7ec;
    border-radius: 50%;
    background: var(--color-white);
    color: #344054;
    font-size: 1.75rem;
    line-height: 1;
    cursor: pointer;
    transition: background-color 150ms ease, border-color 150ms ease;
}

.gallery-nav:hover {
    border-color: #cbd2d9;
    background: #f2f4f7;
}

.gallery-footer {
    display: flex;
    grid-column: 1 / -1;
    align-items: center;
    justify-content: space-between;
    padding: 0.25rem 0.15rem 0;
    color: #667085;
    font-size: 0.75rem;
}

.gallery-dots {
    display: flex;
    gap: 0.35rem;
}

.gallery-dot {
    width: 0.4rem;
    height: 0.4rem;
    border-radius: 50%;
    background: #d0d5dd;
}

.gallery-dot.is-active {
    background: var(--color-persona-dark);
}

.details-info {
    display: flex;
    flex-direction: column;
    gap: 1rem;
}

.details-actions {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 0.875rem;
}

.edit-button,
.delete-button {
    display: grid;
    width: 2.5rem;
    height: 2.5rem;
    place-items: center;
    border: 1px solid #d0d5dd;
    border-radius: 50%;
    background: var(--color-white);
    color: #475467;
    cursor: pointer;
    transition: background-color 150ms ease, border-color 150ms ease;
}

.edit-button:hover {
    border-color: #98a2b3;
    background: #f9fafb;
}

.edit-button svg,
.delete-button svg {
    width: 1.1rem;
    height: 1.1rem;
    fill: none;
    stroke: currentColor;
    stroke-linecap: round;
    stroke-linejoin: round;
    stroke-width: 1.7;
}

.delete-control {
    display: flex;
    align-items: center;
    gap: 0.65rem;
}

.delete-button {
    position: relative;
    border-color: #fecdca;
    color: #b42318;
}

.delete-button:hover {
    background: #fef3f2;
}

.delete-button:disabled {
    cursor: wait;
    opacity: 0.6;
}

.delete-button::before {
    position: absolute;
    inset: -4px;
    border-radius: 50%;
    background: conic-gradient(#d92d20 var(--hold-progress), transparent 0);
    content: "";
    opacity: 0;
    -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 3px), #000 calc(100% - 2px));
    mask: radial-gradient(farthest-side, transparent calc(100% - 3px), #000 calc(100% - 2px));
    pointer-events: none;
}

.delete-button.is-holding::before,
.delete-button.is-complete::before {
    opacity: 1;
}

.delete-error {
    margin: -0.5rem 0 0;
    color: #b42318;
    font-size: 0.8rem;
}

.description {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
    min-height: 7rem;
    padding: 1rem;
    border: 1px solid #eaecf0;
    border-radius: 0.75rem;
    background: #fcfcfd;
}

.description h3,
.links h3 {
    margin: 0;
    font-size: 0.875rem;
    font-weight: 600;
}

.description p {
    margin: 0;
    color: #475467;
    font-size: 0.9rem;
    line-height: 1.5;
}

.links {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.5rem;
}

.links a {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.5rem 0.7rem;
    border: 1px solid #eaecf0;
    border-radius: 0.5rem;
    color: #344054;
    font-size: 0.85rem;
    text-decoration: none;
    transition: background-color 150ms ease, border-color 150ms ease;
}

.links a:hover {
    border-color: #d0d5dd;
    background: #f9fafb;
}

.details-dialog :focus-visible {
    outline: 3px solid rgb(0 133 163 / 40%);
    outline-offset: 2px;
}

@media (max-width: 40rem) {
    .details-layout {
        grid-template-columns: minmax(0, 1fr);
    }

    .recipe-content {
        grid-template-columns: minmax(0, 1fr);
    }

    .image-gallery {
        grid-template-columns: 2.5rem minmax(0, 1fr) 2.5rem;
    }

    .image-placeholder {
        aspect-ratio: 16 / 10;
    }
}
</style>
