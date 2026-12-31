<script setup lang="ts">
import { onBeforeUnmount, ref, watch } from 'vue'
import type { RecipeDraft } from '@/types/recipe'

interface IngredientRow {
    key: number
    name: string
    quantity: string
}

interface InstructionRow {
    key: number
    text: string
}

interface RecipeImage {
    file: File
    previewUrl: string
}

type ReorderableList = 'ingredient' | 'instruction'

const props = defineProps<{
    open: boolean
    submitting: boolean
    submitError: string
}>()

const emit = defineEmits<{
    close: []
    submit: [draft: RecipeDraft]
}>()

const dialog = ref<HTMLDialogElement | null>(null)
const name = ref('')
const description = ref('')
const ingredients = ref<IngredientRow[]>([])
const instructions = ref<InstructionRow[]>([])
const images = ref<RecipeImage[]>([])
const imageInput = ref<HTMLInputElement | null>(null)
const formError = ref('')
const draggedEntry = ref<{ list: ReorderableList; key: number } | null>(null)
const dropTarget = ref<{ list: ReorderableList; key: number } | null>(null)
let nextRowKey = 0

watch(
    () => props.open,
    (open) => {
        if (open) {
            resetForm()
            dialog.value?.showModal()
        } else if (dialog.value?.open) {
            dialog.value.close()
        }
    },
)

function resetForm() {
    releaseImagePreviews()
    name.value = ''
    description.value = ''
    ingredients.value = [createIngredientRow()]
    instructions.value = [createInstructionRow()]
    formError.value = ''
}

function createIngredientRow(): IngredientRow {
    return { key: nextRowKey++, name: '', quantity: '' }
}

function createInstructionRow(): InstructionRow {
    return { key: nextRowKey++, text: '' }
}

function releaseImagePreviews() {
    images.value.forEach((image) => URL.revokeObjectURL(image.previewUrl))
    images.value = []
    if (imageInput.value) {
        imageInput.value.value = ''
    }
}

function selectImages(event: Event) {
    const input = event.target as HTMLInputElement
    const selectedFiles = Array.from(input.files ?? [])
    const availableSlots = 4 - images.value.length
    const acceptedFiles = selectedFiles.slice(0, availableSlots)

    images.value.push(...acceptedFiles.map((file) => ({
        file,
        previewUrl: URL.createObjectURL(file),
    })))

    formError.value = selectedFiles.length > availableSlots
        ? 'You can add up to four images.'
        : ''
    input.value = ''
}

function removeImage(index: number) {
    const [removedImage] = images.value.splice(index, 1)
    if (removedImage) {
        URL.revokeObjectURL(removedImage.previewUrl)
    }
    formError.value = ''
}

function startDragging(list: ReorderableList, key: number, event: DragEvent) {
    draggedEntry.value = { list, key }
    if (event.dataTransfer) {
        event.dataTransfer.effectAllowed = 'move'
        event.dataTransfer.setData('text/plain', `${list}:${key}`)
    }
}

function reorderList<T extends { key: number }>(
    list: ReorderableList,
    rows: T[],
    targetKey: number,
) {
    const source = draggedEntry.value
    if (!source || source.list !== list) {
        clearDragState()
        return
    }

    moveRow(rows, rows.findIndex((row) => row.key === source.key), rows.findIndex((row) => row.key === targetKey))
    clearDragState()
}

function moveRow<T>(rows: T[], fromIndex: number, toIndex: number) {
    if (
        fromIndex < 0 ||
        toIndex < 0 ||
        fromIndex >= rows.length ||
        toIndex >= rows.length ||
        fromIndex === toIndex
    ) {
        return
    }

    const [row] = rows.splice(fromIndex, 1)
    if (row !== undefined) {
        rows.splice(toIndex, 0, row)
    }
}

function moveIngredient(key: number, offset: number) {
    const index = ingredients.value.findIndex((ingredient) => ingredient.key === key)
    moveRow(ingredients.value, index, index + offset)
}

function moveInstruction(key: number, offset: number) {
    const index = instructions.value.findIndex((instruction) => instruction.key === key)
    moveRow(instructions.value, index, index + offset)
}

function clearDragState() {
    draggedEntry.value = null
    dropTarget.value = null
}

function closeDialog() {
    dialog.value?.close()
}

function handleClose() {
    resetForm()
    emit('close')
}

function submitDraft() {
    if (props.submitting) {
        return
    }

    const recipeName = name.value.trim()
    const validIngredients = ingredients.value
        .map(({ name: ingredientName, quantity }) => ({
            name: ingredientName.trim(),
            quantity: quantity.trim(),
        }))
        .filter((ingredient) => ingredient.name)
    const validInstructions = instructions.value
        .map((instruction) => instruction.text.trim())
        .filter(Boolean)

    if (!recipeName) {
        formError.value = 'Enter a recipe name.'
        return
    }
    emit('submit', {
        name: recipeName,
        description: description.value.trim(),
        ingredients: validIngredients,
        instructions: validInstructions,
        images: images.value.map((image) => image.file),
    })
}

onBeforeUnmount(releaseImagePreviews)
</script>

<template>
    <dialog
        ref="dialog"
        class="add-recipe-dialog"
        aria-labelledby="add-recipe-title"
        @click.self="closeDialog"
        @close="handleClose"
    >
        <form class="recipe-form" @submit.prevent="submitDraft">
            <header class="form-header">
                <div>
                    <p class="form-eyebrow">Your collection</p>
                    <h2 id="add-recipe-title">Add a recipe</h2>
                    <p class="form-intro">Save the details you’ll want when it’s time to cook.</p>
                </div>
                <button class="close-button" type="button" aria-label="Close form" @click="closeDialog">
                    &times;
                </button>
            </header>

            <div class="form-body">
                <label class="field">
                    <span>Recipe name</span>
                    <input
                        v-model="name"
                        type="text"
                        maxlength="120"
                        placeholder="e.g. Sunday tomato pasta"
                        required
                    >
                </label>

                <label class="field">
                    <span>Description <span class="optional-label">Optional</span></span>
                    <textarea
                        v-model="description"
                        rows="3"
                        maxlength="1000"
                        placeholder="A short note about this recipe"
                    />
                </label>

                <section class="form-section" aria-labelledby="recipe-images-title">
                    <div class="section-header">
                        <div>
                            <h3 id="recipe-images-title">Images</h3>
                            <p>Add up to four photos for this recipe.</p>
                        </div>
                        <span class="image-count">{{ images.length }} / 4</span>
                    </div>

                    <input
                        ref="imageInput"
                        class="visually-hidden"
                        type="file"
                        accept="image/*"
                        multiple
                        aria-label="Choose recipe images"
                        @change="selectImages"
                    >
                    <div class="image-slots">
                        <div v-for="(_, index) in 4" :key="index" class="image-slot">
                            <template v-if="images[index]">
                                <img :src="images[index].previewUrl" :alt="`Recipe photo ${index + 1}`">
                                <button
                                    class="remove-image"
                                    type="button"
                                    :aria-label="`Remove recipe photo ${index + 1}`"
                                    @click="removeImage(index)"
                                >
                                    &times;
                                </button>
                            </template>
                            <button
                                v-else
                                class="empty-image-slot"
                                type="button"
                                :disabled="images.length >= 4"
                                :aria-label="`Add recipe photo ${index + 1}`"
                                @click="imageInput?.click()"
                            >
                                <span aria-hidden="true">+</span>
                                <span>Add photo</span>
                            </button>
                        </div>
                    </div>
                </section>

                <section class="form-section" aria-labelledby="ingredients-title">
                    <div class="section-header">
                        <div>
                            <h3 id="ingredients-title">Ingredients</h3>
                            <p>List what goes into the recipe.</p>
                        </div>
                    </div>
                    <div class="entry-list">
                        <div
                            v-for="(ingredient, index) in ingredients"
                            :key="ingredient.key"
                            class="ingredient-row"
                            :class="{ 'is-drop-target': dropTarget?.list === 'ingredient' && dropTarget.key === ingredient.key }"
                            @dragover.prevent="dropTarget = { list: 'ingredient', key: ingredient.key }"
                            @drop.prevent="reorderList('ingredient', ingredients, ingredient.key)"
                        >
                            <button
                                class="drag-handle"
                                type="button"
                                draggable="true"
                                :aria-label="`Drag to reorder ingredient ${index + 1}`"
                                @dragstart="startDragging('ingredient', ingredient.key, $event)"
                                @dragend="clearDragState"
                            >
                                <span aria-hidden="true">⠿</span>
                            </button>
                            <label class="visually-hidden" :for="`ingredient-name-${ingredient.key}`">
                                Ingredient {{ index + 1 }}
                            </label>
                            <input
                                :id="`ingredient-name-${ingredient.key}`"
                                v-model="ingredient.name"
                                type="text"
                                placeholder="Ingredient"
                            >
                            <label class="visually-hidden" :for="`ingredient-quantity-${ingredient.key}`">
                                Quantity for ingredient {{ index + 1 }}
                            </label>
                            <input
                                :id="`ingredient-quantity-${ingredient.key}`"
                                v-model="ingredient.quantity"
                                type="text"
                                placeholder="Amount"
                            >
                            <div class="order-controls" role="group" :aria-label="`Reorder ingredient ${index + 1}`">
                                <button
                                    type="button"
                                    :disabled="index === 0"
                                    :aria-label="`Move ingredient ${index + 1} up`"
                                    @click="moveIngredient(ingredient.key, -1)"
                                >↑</button>
                                <button
                                    type="button"
                                    :disabled="index === ingredients.length - 1"
                                    :aria-label="`Move ingredient ${index + 1} down`"
                                    @click="moveIngredient(ingredient.key, 1)"
                                >↓</button>
                            </div>
                            <button
                                class="remove-entry"
                                type="button"
                                :aria-label="`Remove ingredient ${index + 1}`"
                                @click="ingredients.splice(index, 1)"
                            >
                                &times;
                            </button>
                        </div>
                    </div>
                    <button class="add-entry" type="button" @click="ingredients.push(createIngredientRow())">
                        + Add ingredient
                    </button>
                </section>

                <section class="form-section" aria-labelledby="instructions-title">
                    <div class="section-header">
                        <div>
                            <h3 id="instructions-title">Instructions</h3>
                            <p>Break the recipe into clear steps.</p>
                        </div>
                    </div>
                    <ol class="entry-list instruction-entries">
                        <li
                            v-for="(instruction, index) in instructions"
                            :key="instruction.key"
                            :class="{ 'is-drop-target': dropTarget?.list === 'instruction' && dropTarget.key === instruction.key }"
                            @dragover.prevent="dropTarget = { list: 'instruction', key: instruction.key }"
                            @drop.prevent="reorderList('instruction', instructions, instruction.key)"
                        >
                            <span class="step-number" aria-hidden="true">{{ index + 1 }}</span>
                            <button
                                class="drag-handle"
                                type="button"
                                draggable="true"
                                :aria-label="`Drag to reorder step ${index + 1}`"
                                @dragstart="startDragging('instruction', instruction.key, $event)"
                                @dragend="clearDragState"
                            >
                                <span aria-hidden="true">⠿</span>
                            </button>
                            <label class="visually-hidden" :for="`instruction-${instruction.key}`">
                                Step {{ index + 1 }}
                            </label>
                            <textarea
                                :id="`instruction-${instruction.key}`"
                                v-model="instruction.text"
                                rows="2"
                                :placeholder="`Describe step ${index + 1}`"
                            />
                            <div class="order-controls" role="group" :aria-label="`Reorder step ${index + 1}`">
                                <button
                                    type="button"
                                    :disabled="index === 0"
                                    :aria-label="`Move step ${index + 1} up`"
                                    @click="moveInstruction(instruction.key, -1)"
                                >↑</button>
                                <button
                                    type="button"
                                    :disabled="index === instructions.length - 1"
                                    :aria-label="`Move step ${index + 1} down`"
                                    @click="moveInstruction(instruction.key, 1)"
                                >↓</button>
                            </div>
                            <button
                                class="remove-entry"
                                type="button"
                                :aria-label="`Remove step ${index + 1}`"
                                @click="instructions.splice(index, 1)"
                            >
                                &times;
                            </button>
                        </li>
                    </ol>
                    <button class="add-entry" type="button" @click="instructions.push(createInstructionRow())">
                        + Add step
                    </button>
                </section>
            </div>

            <p v-if="formError" class="form-error" role="alert">{{ formError }}</p>
            <p v-if="submitError" class="form-error" role="alert">{{ submitError }}</p>
            <footer class="form-actions">
                <button class="cancel-button" type="button" :disabled="submitting" @click="closeDialog">
                    Cancel
                </button>
                <button class="submit-button" type="submit" :disabled="submitting">
                    {{ submitting ? 'Saving...' : 'Save recipe' }}
                </button>
            </footer>
        </form>
    </dialog>
</template>

<style scoped>
.add-recipe-dialog {
    box-sizing: border-box;
    width: min(94vw, 46rem);
    max-width: none;
    max-height: 92vh;
    padding: 0;
    overflow: auto;
    border: 1px solid #e5e7eb;
    border-radius: 1rem;
    background: #fff;
    color: #1d2939;
    box-shadow: 0 1.5rem 4rem rgb(15 23 42 / 20%);
}

.add-recipe-dialog::backdrop {
    background: rgb(15 23 42 / 50%);
    backdrop-filter: blur(3px);
}

.recipe-form {
    display: flex;
    flex-direction: column;
    max-height: 92vh;
}

.form-header {
    position: sticky;
    top: 0;
    z-index: 1;
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1rem;
    padding: 1.5rem;
    border-bottom: 1px solid #eaecf0;
    background: #fff;
}

.form-eyebrow {
    margin: 0 0 0.3rem;
    color: #667085;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.form-header h2 {
    margin: 0;
    font-size: 1.5rem;
    line-height: 1.25;
}

.form-intro {
    margin: 0.4rem 0 0;
    color: #667085;
    font-size: 0.9rem;
}

.close-button,
.remove-entry,
.remove-image {
    display: grid;
    flex: 0 0 auto;
    width: 2.25rem;
    height: 2.25rem;
    place-items: center;
    border: 0;
    border-radius: 50%;
    background: #f2f4f7;
    color: #344054;
    font-size: 1.35rem;
    line-height: 1;
    cursor: pointer;
}

.form-body {
    display: flex;
    flex-direction: column;
    gap: 1.25rem;
    padding: 1.5rem;
    overflow-y: auto;
}

.field {
    display: flex;
    flex-direction: column;
    gap: 0.45rem;
    color: #344054;
    font-size: 0.875rem;
    font-weight: 600;
}

.optional-label {
    margin-left: 0.35rem;
    color: #667085;
    font-size: 0.75rem;
    font-weight: 400;
}

.field input,
.field textarea,
.ingredient-row input,
.instruction-entries textarea {
    box-sizing: border-box;
    width: 100%;
    padding: 0.7rem 0.8rem;
    border: 1px solid #d0d5dd;
    border-radius: 0.55rem;
    background: #fff;
    color: #1d2939;
    font: inherit;
    font-size: 0.9rem;
}

.field textarea,
.instruction-entries textarea {
    resize: vertical;
}

.form-section {
    display: flex;
    flex-direction: column;
    gap: 0.85rem;
}

.section-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
}

.section-header h3 {
    margin: 0;
    font-size: 1rem;
    font-weight: 600;
}

.section-header p {
    margin: 0.25rem 0 0;
    color: #667085;
    font-size: 0.8rem;
}

.image-count {
    color: #667085;
    font-size: 0.8rem;
    font-weight: 500;
}

.visually-hidden {
    position: absolute;
    width: 1px;
    height: 1px;
    padding: 0;
    margin: -1px;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
    border: 0;
}

.image-slots {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.6rem;
}

.image-slot {
    position: relative;
    min-width: 0;
    aspect-ratio: 1;
    overflow: hidden;
    border: 1px dashed #cbd2d9;
    border-radius: 0.65rem;
    background: #f9fafb;
}

.image-slot img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.empty-image-slot {
    display: flex;
    width: 100%;
    height: 100%;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 0.2rem;
    border: 0;
    background: transparent;
    color: #667085;
    font: inherit;
    font-size: clamp(0.6rem, 2vw, 0.75rem);
    cursor: pointer;
}

.empty-image-slot span:first-child {
    color: #475467;
    font-size: 1.5rem;
}

.empty-image-slot:disabled {
    cursor: default;
    opacity: 0.55;
}

.remove-image {
    position: absolute;
    top: 0.35rem;
    right: 0.35rem;
    width: 1.75rem;
    height: 1.75rem;
    background: rgb(255 255 255 / 92%);
    font-size: 1.1rem;
}

.entry-list {
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
    margin: 0;
    padding: 0;
    list-style: none;
}

.ingredient-row {
    display: grid;
    grid-template-columns: 1.75rem minmax(0, 1fr) minmax(6rem, 0.45fr) auto 2.25rem;
    align-items: center;
    gap: 0.5rem;
}

.ingredient-row.is-drop-target,
.instruction-entries li.is-drop-target {
    border-radius: 0.55rem;
    background: #f2f7fa;
}

.drag-handle {
    display: grid;
    width: 1.75rem;
    height: 2.25rem;
    place-items: center;
    border: 0;
    border-radius: 0.4rem;
    background: transparent;
    color: #667085;
    font-size: 1.25rem;
    cursor: grab;
    user-select: none;
}

.drag-handle:active {
    cursor: grabbing;
}

.order-controls {
    display: flex;
    flex-direction: column;
}

.order-controls button {
    display: grid;
    width: 1.5rem;
    height: 1.1rem;
    place-items: center;
    padding: 0;
    border: 0;
    border-radius: 0.25rem;
    background: transparent;
    color: #475467;
    font-size: 0.8rem;
    line-height: 1;
    cursor: pointer;
}

.order-controls button:hover:not(:disabled) {
    background: #eaecf0;
}

.order-controls button:disabled {
    color: #cbd2d9;
    cursor: default;
}

.remove-entry {
    width: 2.25rem;
    height: 2.25rem;
}

.instruction-entries li {
    display: grid;
    grid-template-columns: 1.6rem 1.75rem minmax(0, 1fr) auto 2.25rem;
    align-items: start;
    gap: 0.5rem;
}

.step-number {
    display: grid;
    width: 1.6rem;
    height: 1.6rem;
    place-items: center;
    border-radius: 50%;
    background: #eef2f6;
    color: #344054;
    font-size: 0.75rem;
    font-weight: 600;
}

.add-entry {
    align-self: flex-start;
    padding: 0.35rem 0;
    border: 0;
    background: transparent;
    color: #344054;
    font: inherit;
    font-size: 0.85rem;
    font-weight: 600;
    cursor: pointer;
}

.form-error {
    margin: 0 1.5rem;
    color: #b42318;
    font-size: 0.85rem;
}

.form-actions {
    position: sticky;
    bottom: 0;
    display: flex;
    justify-content: flex-end;
    gap: 0.65rem;
    padding: 1rem 1.5rem;
    border-top: 1px solid #eaecf0;
    background: #fff;
}

.cancel-button,
.submit-button {
    min-height: 2.65rem;
    padding: 0 1rem;
    border: 1px solid #d0d5dd;
    border-radius: 100px;
    background: #fff;
    color: #344054;
    font: inherit;
    font-size: 0.875rem;
    font-weight: 600;
    cursor: pointer;
}

.cancel-button:disabled,
.submit-button:disabled {
    cursor: wait;
    opacity: 0.65;
}

.submit-button {
    border-color: var(--color-persona-dark);
    background: var(--color-persona-dark);
    color: #fff;
}

.recipe-form :focus-visible {
    outline: 3px solid rgb(0 133 163 / 35%);
    outline-offset: 2px;
}

@media (max-width: 32rem) {
    .add-recipe-dialog {
        width: 100vw;
        max-width: none;
        max-height: 100dvh;
        margin: auto 0 0;
        border-radius: 1rem 1rem 0 0;
    }

    .recipe-form {
        max-height: 94dvh;
    }

    .form-header,
    .form-body {
        padding: 1.1rem;
    }

    .form-actions {
        padding: 0.85rem 1.1rem;
    }

    .ingredient-row {
        grid-template-columns: 1.5rem minmax(0, 1fr) minmax(4.5rem, 0.55fr) auto 2rem;
        gap: 0.3rem;
    }

    .drag-handle {
        width: 1.5rem;
    }

    .instruction-entries li {
        grid-template-columns: 1.4rem 1.5rem minmax(0, 1fr) auto 2rem;
        gap: 0.3rem;
    }

    .remove-entry {
        width: 2rem;
        height: 2rem;
    }
}
</style>
