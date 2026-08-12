const emailForm =
    document.getElementById("emailForm");

const generateBtn =
    document.getElementById("generateBtn");

const loading =
    document.getElementById("loading");

const errorBox =
    document.getElementById("errorBox");

const resultSection =
    document.getElementById("resultSection");

const subjectOutput =
    document.getElementById("subjectOutput");

const bodyOutput =
    document.getElementById("bodyOutput");

const pointInput =
    document.getElementById("key_points");

const pointCount =
    document.getElementById("pointCount");

const regenerateBtn =
    document.getElementById("regenerateBtn");

const copyAllBtn =
    document.getElementById("copyAllBtn");

const newEmailBtn =
    document.getElementById("newEmailBtn");


/* ============================================================
   CHARACTER COUNTER
============================================================ */

pointInput.addEventListener(
    "input",
    () => {

        pointCount.textContent =
            `${pointInput.value.length} / 4000`;

    }
);


/* ============================================================
   GENERATE EMAIL
============================================================ */

emailForm.addEventListener(
    "submit",
    async (event) => {

        event.preventDefault();

        await generateEmail();

    }
);


/* ============================================================
   GENERATE FUNCTION
============================================================ */

async function generateEmail() {

    hideError();

    resultSection.classList.add(
        "hidden"
    );


    const purpose =
        document
            .getElementById("purpose")
            .value
            .trim();


    const recipient =
        document
            .getElementById("recipient")
            .value
            .trim();


    const tone =
        document
            .getElementById("tone")
            .value;


    const keyPoints =
        document
            .getElementById("key_points")
            .value
            .trim();


    const length =
        document
            .getElementById("length")
            .value;


    /* --------------------------------------------------------
       CLIENT VALIDATION
    -------------------------------------------------------- */

    if (!purpose) {

        showError(
            "Please enter the email purpose."
        );

        return;

    }


    if (!recipient) {

        showError(
            "Please enter the recipient."
        );

        return;

    }


    if (!keyPoints) {

        showError(
            "Please enter the key points you want to include."
        );

        return;

    }


    /* --------------------------------------------------------
       LOADING
    -------------------------------------------------------- */

    setLoading(true);


    const formData =
        new FormData();


    formData.append(
        "purpose",
        purpose
    );


    formData.append(
        "recipient",
        recipient
    );


    formData.append(
        "tone",
        tone
    );


    formData.append(
        "key_points",
        keyPoints
    );


    formData.append(
        "length",
        length
    );


    try {

        const response =
            await fetch(
                "/generate",
                {

                    method: "POST",

                    body: formData

                }
            );


        const result =
            await response.json();


        if (!response.ok) {

            throw new Error(
                result.error ||
                `Server returned HTTP ${response.status}.`
            );

        }


        if (!result.success) {

            throw new Error(
                result.error ||
                "Email generation failed."
            );

        }


        /* ----------------------------------------------------
           DISPLAY RESULT
        ---------------------------------------------------- */

        subjectOutput.textContent =
            result.data.subject;


        bodyOutput.textContent =
            result.data.body;


        resultSection.classList.remove(
            "hidden"
        );


        resultSection.scrollIntoView({

            behavior: "smooth",

            block: "start"

        });


    } catch (error) {

        console.error(
            error
        );


        showError(
            error.message ||
            "Something went wrong while generating the email."
        );

    } finally {

        setLoading(false);

    }

}


/* ============================================================
   LOADING STATE
============================================================ */

function setLoading(
    isLoading
) {

    if (isLoading) {

        loading.classList.remove(
            "hidden"
        );


        generateBtn.disabled =
            true;


        generateBtn.innerHTML =
            "⏳ Generating Email...";

    } else {

        loading.classList.add(
            "hidden"
        );


        generateBtn.disabled =
            false;


        generateBtn.innerHTML =
            "✨ Generate Email";

    }

}


/* ============================================================
   ERROR
============================================================ */

function showError(
    message
) {

    errorBox.textContent =
        message;


    errorBox.classList.remove(
        "hidden"
    );


    errorBox.scrollIntoView({

        behavior: "smooth",

        block: "center"

    });

}


function hideError() {

    errorBox.textContent =
        "";


    errorBox.classList.add(
        "hidden"
    );

}


/* ============================================================
   REGENERATE
============================================================ */

regenerateBtn.addEventListener(
    "click",
    async () => {

        await generateEmail();

    }
);


/* ============================================================
   COPY INDIVIDUAL FIELD
============================================================ */

document
    .querySelectorAll(".copy-field")
    .forEach(
        button => {

            button.addEventListener(
                "click",
                async () => {

                    const field =
                        button.dataset.copy;


                    let text = "";


                    if (
                        field === "subject"
                    ) {

                        text =
                            subjectOutput.textContent;

                    }


                    if (
                        field === "body"
                    ) {

                        text =
                            bodyOutput.textContent;

                    }


                    if (!text) {

                        return;

                    }


                    await copyText(
                        text,
                        button
                    );

                }
            );

        }
    );


/* ============================================================
   COPY ENTIRE EMAIL
============================================================ */

copyAllBtn.addEventListener(
    "click",
    async () => {

        const subject =
            subjectOutput.textContent;


        const body =
            bodyOutput.textContent;


        const fullEmail =
`Subject: ${subject}

${body}`;


        await copyText(
            fullEmail,
            copyAllBtn
        );

    }
);


/* ============================================================
   COPY FUNCTION
============================================================ */

async function copyText(
    text,
    button
) {

    try {

        await navigator.clipboard.writeText(
            text
        );


        const originalText =
            button.textContent;


        button.textContent =
            "✅ Copied!";


        setTimeout(
            () => {

                button.textContent =
                    originalText;

            },
            1800
        );


    } catch (error) {

        showError(
            "Unable to copy the text. Please copy it manually."
        );

    }

}


/* ============================================================
   CREATE NEW EMAIL
============================================================ */

newEmailBtn.addEventListener(
    "click",
    () => {

        emailForm.reset();


        pointCount.textContent =
            "0 / 4000";


        resultSection.classList.add(
            "hidden"
        );


        hideError();


        window.scrollTo({

            top: 0,

            behavior: "smooth"

        });


        document
            .getElementById("purpose")
            .focus();

    }
);