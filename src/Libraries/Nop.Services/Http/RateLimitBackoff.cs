using Nop.Core.Http;

namespace Nop.Services.Http;

/// <summary>
/// Helper for calculating exponential backoff delays after HTTP 429 responses
/// </summary>
public static partial class RateLimitBackoff
{
    /// <summary>
    /// Calculates the delay before the next retry attempt
    /// </summary>
    /// <param name="attempt">1-based retry attempt number</param>
    /// <param name="retryAfter">Optional Retry-After delay from the remote response</param>
    /// <param name="baseDelay">Optional base delay; defaults to <see cref="NopRateLimitDefaults.BaseDelay"/></param>
    /// <param name="maxDelay">Optional max delay; defaults to <see cref="NopRateLimitDefaults.MaxDelay"/></param>
    /// <returns>Delay to wait before retrying</returns>
    public static TimeSpan GetDelay(int attempt, TimeSpan? retryAfter = null, TimeSpan? baseDelay = null, TimeSpan? maxDelay = null)
    {
        if (retryAfter is { } ra && ra > TimeSpan.Zero)
            return ra;

        ArgumentOutOfRangeException.ThrowIfLessThan(attempt, 1);

        var baseMs = (baseDelay ?? NopRateLimitDefaults.BaseDelay).TotalMilliseconds;
        var delay = TimeSpan.FromMilliseconds(baseMs * Math.Pow(2, attempt - 1));
        var cap = maxDelay ?? NopRateLimitDefaults.MaxDelay;

        return delay > cap ? cap : delay;
    }

    /// <summary>
    /// Tries to parse a Retry-After header value (seconds or HTTP-date)
    /// </summary>
    /// <param name="retryAfterValues">Header values</param>
    /// <param name="delay">Parsed delay when successful</param>
    /// <returns>True when a usable delay was parsed</returns>
    public static bool TryParseRetryAfter(IEnumerable<string> retryAfterValues, out TimeSpan delay)
    {
        delay = TimeSpan.Zero;

        foreach (var value in retryAfterValues ?? [])
        {
            if (string.IsNullOrWhiteSpace(value))
                continue;

            if (int.TryParse(value, out var seconds) && seconds >= 0)
            {
                delay = TimeSpan.FromSeconds(seconds);
                return true;
            }

            if (DateTimeOffset.TryParse(value, out var date))
            {
                var until = date - DateTimeOffset.UtcNow;
                if (until > TimeSpan.Zero)
                {
                    delay = until;
                    return true;
                }
            }
        }

        return false;
    }
}
