// Send JSON data to server
async function sendJsonData(data, url) {
    try {
        const response = await fetch(url, {
            method: 'POST', 
            headers: { 'content-Type': 'application/json'},
            body: JSON.stringify(data)
        })
        if (!response.ok) {
            const errorData = await response.json();
            alert(`Error: ${errorData.message}`);
        }
        location.reload();
        return await response.json();
    }
    catch (err) {
        console.error(err);
        alert('An error occured. Please try again.');
    }
}