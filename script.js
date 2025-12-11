const DATA_URL = "https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_REPO/main/data.json";

fetch(DATA_URL)
.then(res => res.json())
.then(data => {
    const container = document.getElementById('files');
    data.forEach(file => {
        const box = document.createElement('div');
        box.className = 'file-box';
        box.innerHTML = `
            <h2>${file.name}</h2>
            <p>${file.desc}</p>
            <a class="download-btn" href="${file.url}" download>تحميل مباشر</a>
        `;
        container.appendChild(box);
    });
})
.catch(err => {
    document.getElementById('files').innerHTML = "خطأ في تحميل البيانات!";
});