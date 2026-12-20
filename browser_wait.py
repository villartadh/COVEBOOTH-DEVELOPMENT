"""Use Playwright's driver directly to poll without enabling page eval."""
from time import monotonic
def ready(page,condition,seconds=6):
 end=monotonic()+seconds
 while not page.evaluate(condition):
  if monotonic()>=end:
   raise AssertionError(condition+' | '+page.inner_text('#msg'))
  page.wait_for_timeout(40)
