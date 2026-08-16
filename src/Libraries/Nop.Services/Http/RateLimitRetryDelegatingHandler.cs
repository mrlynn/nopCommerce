using System.Net;
using Microsoft.Extensions.DependencyInjection;
using Nop.Core.Http;
using Nop.Services.Logging;
using LogLevel = Nop.Core.Domain.Logging.LogLevel;

namespace Nop.Services.Http;

/// <summary>
/// HTTP message handler that retries outbound requests on HTTP 429 with exponential backoff
/// and writes rate limit events to the system log
/// </summary>
public partial class RateLimitRetryDelegatingHandler : DelegatingHandler
{
    #region Fields

    protected readonly IServiceScopeFactory _serviceScopeFactory;

    #endregion

    #region Ctor

    public RateLimitRetryDelegatingHandler(IServiceScopeFactory serviceScopeFactory)
    {
        _serviceScopeFactory = serviceScopeFactory;
    }

    #endregion

    #region Utilities

    /// <summary>
    /// Inserts a rate limit event into the system log
    /// </summary>
    protected virtual async Task LogRateLimitEventAsync(string shortMessage, string fullMessage)
    {
        try
        {
            using var scope = _serviceScopeFactory.CreateScope();
            var logger = scope.ServiceProvider.GetService<ILogger>();
            if (logger is null || !logger.IsEnabled(LogLevel.Warning))
                return;

            await logger.InsertLogAsync(LogLevel.Warning, shortMessage, fullMessage);
        }
        catch
        {
            // never fail the HTTP call because logging failed
        }
    }

    /// <summary>
    /// Reads Retry-After from the response when present
    /// </summary>
    protected virtual TimeSpan? GetRetryAfter(HttpResponseMessage response)
    {
        var retryAfterHeader = response.Headers.RetryAfter;

        if (retryAfterHeader?.Delta is { } delta)
            return delta;

        if (retryAfterHeader?.Date is { } date)
        {
            var until = date - DateTimeOffset.UtcNow;
            if (until > TimeSpan.Zero)
                return until;
        }

        if (response.Headers.TryGetValues("Retry-After", out var values) &&
            RateLimitBackoff.TryParseRetryAfter(values, out var parsed))
            return parsed;

        return null;
    }

    /// <summary>
    /// Builds a request copy from the original request metadata and buffered content
    /// </summary>
    protected virtual HttpRequestMessage CreateRequest(HttpRequestMessage request, byte[] contentBytes)
    {
        var clone = new HttpRequestMessage(request.Method, request.RequestUri)
        {
            Version = request.Version,
            VersionPolicy = request.VersionPolicy
        };

        foreach (var header in request.Headers)
            clone.Headers.TryAddWithoutValidation(header.Key, header.Value);

        foreach (var option in request.Options)
            clone.Options.TryAdd(option.Key, option.Value);

        if (contentBytes == null)
            return clone;

        clone.Content = new ByteArrayContent(contentBytes);
        if (request.Content != null)
        {
            foreach (var header in request.Content.Headers)
                clone.Content.Headers.TryAddWithoutValidation(header.Key, header.Value);
        }

        return clone;
    }

    #endregion

    #region Methods

    /// <inheritdoc />
    protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken)
    {
        ArgumentNullException.ThrowIfNull(request);

        // buffer content once so retries can resend the body
        byte[] contentBytes = null;
        if (request.Content != null)
            contentBytes = await request.Content.ReadAsByteArrayAsync(cancellationToken);

        HttpResponseMessage response = null;

        for (var attempt = 0; attempt <= NopRateLimitDefaults.MaxRetryAttempts; attempt++)
        {
            using var attemptRequest = CreateRequest(request, contentBytes);

            response?.Dispose();
            response = await base.SendAsync(attemptRequest, cancellationToken);

            if (response.StatusCode != HttpStatusCode.TooManyRequests)
                return response;

            var requestUri = request.RequestUri?.ToString() ?? string.Empty;
            var retryAfter = GetRetryAfter(response);

            if (attempt >= NopRateLimitDefaults.MaxRetryAttempts)
            {
                await LogRateLimitEventAsync(
                    $"{NopRateLimitDefaults.LogMessagePrefix} outbound HTTP 429, retries exhausted",
                    $"Request to '{requestUri}' returned 429 Too Many Requests after {NopRateLimitDefaults.MaxRetryAttempts} retries.");
                return response;
            }

            var delay = RateLimitBackoff.GetDelay(attempt + 1, retryAfter);

            await LogRateLimitEventAsync(
                $"{NopRateLimitDefaults.LogMessagePrefix} outbound HTTP 429, retry attempt {attempt + 1}",
                $"Request to '{requestUri}' returned 429 Too Many Requests. Waiting {delay.TotalSeconds:0.###}s before retry {attempt + 1}/{NopRateLimitDefaults.MaxRetryAttempts}.");

            await Task.Delay(delay, cancellationToken);
        }

        return response;
    }

    #endregion
}
