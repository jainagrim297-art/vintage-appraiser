document.addEventListener('DOMContentLoaded', () => {
    // UI Elements
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const loadingState = document.getElementById('loading');
    const resultsCard = document.getElementById('results');
    const errorBox = document.getElementById('errorBox');
    const errorText = document.getElementById('errorText');
    const resetBtn = document.getElementById('resetBtn');
    const previewImage = document.getElementById('previewImage');

    // Click to browse
    dropzone.addEventListener('click', () => fileInput.click());

    // File input change
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFile(e.target.files[0]);
        }
    });

    // Drag and Drop Events
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropzone.addEventListener(eventName, () => dropzone.classList.add('dragover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, () => dropzone.classList.remove('dragover'), false);
    });

    dropzone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    });

    // Handle CTRL+V Paste Event universally on the window
    window.addEventListener('paste', (e) => {
        // Prevent default only if we actually have an image to paste
        const items = (e.clipboardData || e.originalEvent.clipboardData).items;
        for (let item of items) {
            if (item.type.indexOf('image') === 0) {
                e.preventDefault();
                const file = item.getAsFile();
                handleFile(file);
                return; // Only process the first image
            }
        }
    });

    // Reset UI state
    resetBtn.addEventListener('click', () => {
        resultsCard.classList.add('hidden');
        errorBox.classList.add('hidden');
        dropzone.classList.remove('hidden');
        fileInput.value = ''; // Clear input
    });

    function handleFile(file) {
        // Only accept images
        if (!file.type.startsWith('image/')) {
            showError("Please upload an image file.");
            return;
        }

        // Object URL for local preview
        const blobUrl = URL.createObjectURL(file);
        previewImage.src = blobUrl;
        previewImage.onload = () => URL.revokeObjectURL(blobUrl);

        // UI transitions
        errorBox.classList.add('hidden');
        dropzone.classList.add('hidden');
        loadingState.classList.remove('hidden');
        resultsCard.classList.add('hidden');

        // Submit API POST request
        uploadImage(file);
    }

    async function uploadImage(file) {
        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('/api/appraise/', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error(`Server returned ${response.status}`);
            }

            const data = await response.json();
            
            // Populate results
            document.getElementById('resBrand').textContent = data.predicted_brand;
            document.getElementById('resConfidence').textContent = (data.confidence * 100).toFixed(1) + '%';
            document.getElementById('resEra').textContent = data.estimated_era;
            document.getElementById('resPrice').textContent = data.estimated_price;

            // Transition UI
            loadingState.classList.add('hidden');
            resultsCard.classList.remove('hidden');

        } catch (err) {
            loadingState.classList.add('hidden');
            dropzone.classList.remove('hidden');
            showError("Failed to appraise image: " + err.message);
        }
    }

    function showError(msg) {
        errorText.textContent = msg;
        errorBox.classList.remove('hidden');
    }
});
