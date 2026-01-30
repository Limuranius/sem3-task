var IMAGE_ID = null;

function getTimestampString() {
    const now = new Date();
    
    // Get individual date/time components
    const year = now.getFullYear();
    const month = String(now.getMonth() + 1).padStart(2, '0');
    const day = String(now.getDate()).padStart(2, '0');
    const hours = String(now.getHours()).padStart(2, '0');
    const minutes = String(now.getMinutes()).padStart(2, '0');
    const seconds = String(now.getSeconds()).padStart(2, '0');
    const milliseconds = String(now.getMilliseconds()).padStart(3, '0');
    
    // Format: YYYYMMDDHHMMSSmmm
    return `${year}${month}${day}${hours}${minutes}${seconds}${milliseconds}`;
}

function send_image() {
    const fileInput = document.getElementById('imageInput')
    const formData = new FormData()
    var id = getTimestampString()
    const data = {id: id}
    formData.append('image', fileInput.files[0]);
    formData.append('id', id);
    IMAGE_ID = id
    
    const response = fetch('/send_image', {
        method: 'POST',
        body: formData
    });
    const result = response.json;
}

function send_corners() {
    get_info().then(info => {
        var corners = info["corners"]
        
        var data = {
            "id": IMAGE_ID,
            "corners": corners,
        }

        // const formData = new FormData()
        // formData.append('id', IMAGE_ID);
        // formData.append('corners', corners);

        
        
        fetch('/send_corners', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            // body: formData,
            body: JSON.stringify(data),
        });
    })            
}

async function get_info() {
    const params = new URLSearchParams({id: IMAGE_ID}).toString()
    const response = await fetch(`/get_info?${params}`)
    return await response.json()
}

function show_info() {
    get_info().then(info => {
        console.log(info.corners)
        document.getElementById('info_p').innerText = `id=${info.id}, corners=${info.corners}, sfen=${info.sfen}`
    })
}


function displayImage() {
    const fileInput = document.getElementById('imageInput');
    const imageContainer = document.getElementById('imageContainer');
    
    // Check if a file was selected
    if (!fileInput.files || fileInput.files.length === 0) {
        alert('Please select an image first!');
        return;
    }
    
    const file = fileInput.files[0];
    
    // Check if it's actually an image
    if (!file.type.match('image.*')) {
        alert('Please select an image file!');
        return;
    }
    
    // Create a FileReader to read the image
    const reader = new FileReader();
    
    // When the image is loaded
    reader.onload = function(e) {
        // Clear the container
        imageContainer.innerHTML = '';
        
        // Create and display the image
        const img = document.createElement('img');
        img.src = e.target.result;
        img.alt = 'Uploaded Image';
        
        // Add some basic attributes
        img.style.maxWidth = '500px';
        img.style.maxHeight = '500px';
        
        // Add the image to the container
        imageContainer.appendChild(img);
        
        // Also show file info
        const info = document.createElement('p');
        info.innerHTML = `File: ${file.name}<br>Size: ${file.size} bytes<br>Type: ${file.type}`;
        imageContainer.appendChild(info);
    };
    
    // Read the image file as a data URL
    reader.readAsDataURL(file);
}

// Optional: Display image immediately when file is selected
document.getElementById('imageInput').addEventListener('change', function() {
    // You can uncomment this line to display image immediately on file selection
    // displayImage();
});