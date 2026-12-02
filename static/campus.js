document.addEventListener('DOMContentLoaded', () => {
  const menuButton = document.querySelector('.menu-toggle');
  const navigation = document.querySelector('.site-nav');
  if (menuButton && navigation) {
    menuButton.addEventListener('click', () => {
      const expanded = menuButton.getAttribute('aria-expanded') === 'true';
      menuButton.setAttribute('aria-expanded', String(!expanded));
      navigation.classList.toggle('is-open', !expanded);
    });
  }

  document.querySelectorAll('input[type="password"]').forEach((input) => {
    const toggle = document.createElement('button');
    toggle.type = 'button';
    toggle.className = 'password-toggle';
    toggle.textContent = 'Show';
    toggle.setAttribute('aria-label', 'Show password');
    input.insertAdjacentElement('afterend', toggle);
    toggle.addEventListener('click', () => {
      const showing = input.type === 'text';
      input.type = showing ? 'password' : 'text';
      toggle.textContent = showing ? 'Show' : 'Hide';
      toggle.setAttribute('aria-label', showing ? 'Show password' : 'Hide password');
    });
  });

  document.querySelectorAll('[data-camera-form]').forEach((form) => {
    const input = form.querySelector('input[type="file"]');
    const startButton = form.querySelector('[data-camera-start]');
    const captureButton = form.querySelector('[data-camera-capture]');
    const retakeButton = form.querySelector('[data-camera-retake]');
    const video = form.querySelector('[data-camera-preview]');
    const photo = form.querySelector('[data-camera-photo]');
    const filePreview = form.querySelector('[data-file-preview]');
    const canvas = form.querySelector('[data-camera-canvas]');
    const status = form.querySelector('[data-camera-status]');
    if (!input || !startButton || !captureButton || !video || !canvas || !status) return;

    let stream;
    let capturedUrl;
    let filePreviewUrl;
    const stopCamera = () => {
      if (stream) stream.getTracks().forEach((track) => track.stop());
      stream = undefined;
      video.srcObject = null;
    };

    input.addEventListener('change', () => {
      const file = input.files && input.files[0];
      if (filePreviewUrl) URL.revokeObjectURL(filePreviewUrl);
      filePreviewUrl = undefined;
      if (capturedUrl) URL.revokeObjectURL(capturedUrl);
      capturedUrl = undefined;
      if (!file || !filePreview) return;
      stopCamera();
      filePreviewUrl = URL.createObjectURL(file);
      filePreview.src = filePreviewUrl;
      filePreview.hidden = false;
      photo.hidden = true;
      video.hidden = true;
      captureButton.hidden = true;
      retakeButton.hidden = true;
      startButton.hidden = false;
      status.textContent = 'Photo selected. It will be uploaded with your report.';
    });

    startButton.addEventListener('click', async () => {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        status.textContent = 'Camera access is not available in this browser. You can upload a photo instead.';
        return;
      }
      try {
        stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
        video.srcObject = stream;
        video.hidden = false;
        photo.hidden = true;
        filePreview.hidden = true;
        captureButton.hidden = false;
        startButton.hidden = true;
        status.textContent = 'Camera ready. Take a photo when you are ready.';
      } catch (error) {
        status.textContent = error.name === 'NotAllowedError'
          ? 'Camera permission was denied. Allow camera access or upload an existing photo.'
          : 'Could not open the camera. You can upload an existing photo instead.';
      }
    });

    captureButton.addEventListener('click', () => {
      if (!video.videoWidth || !video.videoHeight) {
        status.textContent = 'The camera is still starting. Please try again in a moment.';
        return;
      }
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      canvas.getContext('2d').drawImage(video, 0, 0);
      canvas.toBlob((blob) => {
        if (!blob) {
          status.textContent = 'The photo could not be captured. Please try again.';
          return;
        }
        const file = new File([blob], `campus-finds-${Date.now()}.jpg`, { type: 'image/jpeg' });
        const transfer = new DataTransfer();
        transfer.items.add(file);
        input.files = transfer.files;
        if (filePreviewUrl) URL.revokeObjectURL(filePreviewUrl);
        filePreviewUrl = undefined;
        filePreview.hidden = true;
        if (capturedUrl) URL.revokeObjectURL(capturedUrl);
        capturedUrl = URL.createObjectURL(blob);
        photo.src = capturedUrl;
        photo.hidden = false;
        video.hidden = true;
        captureButton.hidden = true;
        retakeButton.hidden = false;
        status.textContent = 'Photo captured. It will be uploaded with your report.';
        stopCamera();
      }, 'image/jpeg', 0.9);
    });

    if (retakeButton) {
      retakeButton.addEventListener('click', () => {
        input.value = '';
        if (capturedUrl) URL.revokeObjectURL(capturedUrl);
        capturedUrl = undefined;
        if (filePreviewUrl) URL.revokeObjectURL(filePreviewUrl);
        filePreviewUrl = undefined;
        filePreview.hidden = true;
        photo.hidden = true;
        startButton.hidden = false;
        retakeButton.hidden = true;
        status.textContent = 'You can retake the photo or choose a file to upload.';
      });
    }

    form.addEventListener('submit', stopCamera);
    window.addEventListener('beforeunload', () => {
      stopCamera();
      if (capturedUrl) URL.revokeObjectURL(capturedUrl);
      if (filePreviewUrl) URL.revokeObjectURL(filePreviewUrl);
    });
  });
});
