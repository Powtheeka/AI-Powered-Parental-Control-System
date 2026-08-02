async function sendOTP() {

    const email = document.getElementById("email").value;

    const response = await fetch("http://127.0.0.1:8000/auth/send-otp/", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            email: email
        })
    });

    const data = await response.json();

    document.getElementById("response").innerText = data.message;

}