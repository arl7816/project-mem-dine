
<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import InfoCard from './InfoCard.vue'
import { useRouter } from 'vue-router'
import { userService } from '../../api/services/userService.ts';

const router = useRouter();

const cards = ['Card 1', 'Card 2', 'Card 3']
const imagePlaceholders = ['Image placeholder 1', 'Image placeholder 2']
const searchQuery = ref('')
const filteredCards = computed(() => {
    const query = searchQuery.value.trim().toLowerCase()
    return cards.filter((card) => card.toLowerCase().includes(query))
})
const selectedCard = ref<string | null>(null)
const detailsDialog = ref<HTMLDialogElement | null>(null)
const currentImageIndex = ref(0)
const deleteHoldProgress = ref(0)
const deleteHoldDuration = 1800
let deleteHoldStartedAt: number | null = null
let deleteHoldFrame: number | null = null

watch(selectedCard, (title) => {
    if (title) {
        currentImageIndex.value = 0
        detailsDialog.value?.showModal()
    }
})

function showPreviousImage() {
    currentImageIndex.value =
        (currentImageIndex.value - 1 + imagePlaceholders.length) % imagePlaceholders.length
}

function showNextImage() {
    currentImageIndex.value = (currentImageIndex.value + 1) % imagePlaceholders.length
}

function startDeleteHold() {
    if (deleteHoldStartedAt !== null || !selectedCard.value) {
        return
    }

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
            console.log('Delete recipe requested:', selectedCard.value)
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

function closeDetails() {
    detailsDialog.value?.close()
}

function clearSelection() {
    cancelDeleteHold()
    selectedCard.value = null
}

onBeforeUnmount(cancelDeleteHold)

async function logOut(){
    const response = await userService.logout(); 

    if (response.status = 'success'){
        router.push({
            name: 'login',
            query: {
                accept: 'You have been logged out'
            }
        })   
    }
}

</script>

<template>
    <div class="header">
        <div class="title">
            Placeholder text
        </div>
        
        <div class="button-container">
            <input type="button" value="Log Out" class="log-out-button"
            @click="logOut">
        </div>

    </div>

    <div class="main-body">
        <div class="recipe-toolbar">
            <label class="visually-hidden" for="recipe-search">Search recipes</label>
            <input
                id="recipe-search"
                v-model="searchQuery"
                class="recipe-search"
                type="search"
                placeholder="Search recipes"
            >
            <button class="add-recipe-button" type="button">Add Recipe</button>
        </div>

        <p v-if="filteredCards.length === 0" class="empty-search">
            No recipes found.
        </p>
        <InfoCard
            v-for="card in filteredCards"
            :key="card"
            :title="card"
            @select="selectedCard = $event"
        />
    </div>

    <dialog
        ref="detailsDialog"
        class="details-dialog"
        aria-labelledby="details-title"
        @click.self="closeDetails"
        @close="clearSelection"
    >
        <button class="close-button" type="button" aria-label="Close details" @click="closeDetails">
            &times;
        </button>
        <h2 id="details-title">{{ selectedCard }}</h2>
        <div class="details-layout">
            <div class="image-gallery" aria-label="Recipe images">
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
            </div>

            <div class="details-info">
                <div class="details-actions">
                    <button class="edit-button" type="button" :aria-label="`Edit ${selectedCard}`">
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
                            :aria-label="`Hold to delete ${selectedCard}`"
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
                    </div>
                </div>
                <div class="description">
                    <p>This is a description</p>
                </div>
                <div class="links">
                    <p>Links <span aria-hidden="true">&#128279;</span></p>
                    <a href="#link-1" @click.prevent>Link 1</a>
                    <a href="#link-2" @click.prevent>Link 2</a>
                </div>
            </div>
        </div>
    </dialog>

    <div class="footer">

    </div>
</template>


<style scoped>

.main-body{
    box-sizing: border-box;
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 8rem), 1fr));
    align-content: start;
    gap: 1rem;
    width: min(100%, 76rem);
    min-height: 100vh;
    margin: 0 auto;
    padding: 8.5rem 1rem 8rem;
}

.recipe-toolbar {
    display: flex;
    grid-column: 1 / -1;
    gap: 0.75rem;
    width: 100%;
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

.recipe-search {
    box-sizing: border-box;
    flex: 1;
    min-width: 0;
    height: 48px;
    padding: 0 0.9rem;
    border: 1.5px solid var(--color-persona-dark);
    border-radius: 8px;
    background: var(--color-white);
    color: var(--color-black);
    font: inherit;
}

.add-recipe-button {
    box-sizing: border-box;
    min-height: 48px;
    padding: 0 1.25rem;
    border: 1.5px solid var(--color-persona-dark);
    border-radius: 100px;
    background: var(--color-white);
    color: var(--color-black);
    font: inherit;
    font-weight: 500;
    white-space: nowrap;
    cursor: pointer;
}

.empty-search {
    grid-column: 1 / -1;
    margin: 0;
}

.title {
    font-size: 2rem;
    font-weight: normal;
    margin-bottom: 24px;
    font-family: sans-serif;
}

.button-container {
    position: absolute;
    bottom: 24px;
    right: 24px;
}

.header{
    box-sizing: border-box;
    border-bottom: 2px solid var(--color-black);
    padding-bottom: 50px;
    width: 100%; 
    position: fixed;
    top: 0;
    left: 0;
    z-index: 2;
}

.footer{
    border-top: 2px solid var(--color-black);
    padding-top: 70px;
    width: 100%;
    bottom: 0;
    left: 0; 
    position: fixed;
}

.log-out-button {
    background-color: var(--color-white);
    border: 1.5px solid var(--color-persona-dark);
    border-radius: 100px;
    height: 48px;
    width: 96px;
    text-align: center;
    font-size: 1rem;
    font-weight: 500;
    box-sizing: border-box;
    cursor: pointer;
}

.details-dialog {
    box-sizing: border-box;
    width: min(94vw, 52rem);
    max-width: none;
    padding: 2rem 1rem 1.5rem;
    max-height: 90vh;
    overflow: auto;
    border: 0;
    background: var(--color-white);
    color: var(--color-black);
}

.details-dialog::backdrop {
    background: rgb(0 0 0 / 45%);
}

.close-button {
    position: absolute;
    top: 0.4rem;
    right: 0.5rem;
    border: 0;
    background: transparent;
    color: var(--color-persona-dark);
    font-size: 1.75rem;
    line-height: 1;
    cursor: pointer;
}

.details-dialog h2 {
    margin: 0 0 1.5rem;
    padding: 0 0 0.15rem 0.35rem;
    border-bottom: 1px solid var(--color-black);
    font-size: 1.5rem;
    font-weight: 400;
}

.details-layout {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    gap: 1.25rem;
}

.image-gallery {
    display: grid;
    grid-template-columns: 2.5rem minmax(0, 1fr) 2.5rem;
    align-items: center;
    gap: 0.5rem;
}

.image-placeholder {
    box-sizing: border-box;
    display: grid;
    place-items: center;
    width: 100%;
    max-width: 16rem;
    aspect-ratio: 1;
    justify-self: center;
    border-radius: 8px;
    background: #f0f2f4;
    color: #5b6570;
    text-align: center;
}

.gallery-nav {
    width: 2.5rem;
    height: 2.5rem;
    border: 1px solid var(--color-persona-dark);
    border-radius: 50%;
    background: var(--color-white);
    color: var(--color-persona-dark);
    font-size: 1.75rem;
    line-height: 1;
    cursor: pointer;
}

.details-info {
    display: flex;
    flex-direction: column;
    gap: 0.9rem;
}

.details-actions {
    display: flex;
    min-height: 2.75rem;
    align-items: center;
    justify-content: flex-end;
    gap: 0.75rem;
}

.edit-button,
.delete-button {
    display: grid;
    width: 2.75rem;
    height: 2.75rem;
    place-items: center;
    border: 1px solid var(--color-persona-dark);
    border-radius: 50%;
    background: var(--color-white);
    color: var(--color-persona-dark);
    cursor: pointer;
}

.edit-button svg,
.delete-button svg {
    width: 1.2rem;
    height: 1.2rem;
    fill: none;
    stroke: currentColor;
    stroke-linecap: round;
    stroke-linejoin: round;
    stroke-width: 1.7;
}

.delete-control {
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

.delete-button {
    position: relative;
    color: #b42318;
}

.delete-button::before {
    position: absolute;
    inset: -5px;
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

.description {
    display: flex;
    min-height: 8rem;
    align-items: center;
    padding: 0.4rem;
    border: 1.5px solid var(--color-persona-dark);
    border-radius: 9px;
}

.description p {
    margin: 0;
}

.links {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 0.25rem;
    padding: 0 0.2rem;
}

.links p {
    margin: 0;
}

.links a {
    color: #0085a3;
    font-style: italic;
    text-decoration: underline;
}

@media (max-width: 40rem) {
    .details-layout {
        grid-template-columns: minmax(0, 1fr);
    }

    .image-gallery {
        grid-template-columns: 2.5rem minmax(0, 1fr) 2.5rem;
    }
}

</style>
