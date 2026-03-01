from app.safety_execute_code import execute_code_sandbox

text = '''
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://demo.playwright.dev/todomvc/#/")
    page.get_by_role("textbox", name="What needs to be done?").click()
    page.get_by_role("textbox", name="What needs to be done?").fill("ffsfdefetfe")
    page.get_by_role("textbox", name="What needs to be done?").press("Enter")
    page.get_by_role("link", name="All").click()
    page.goto("https://demo.playwright.dev/")
'''

print(execute_code_sandbox(text))